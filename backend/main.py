"""
KathaChitra - Cultural Storytelling Platform

Main FastAPI application.
Endpoints for story, image, and video generation.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
from contextlib import asynccontextmanager
import asyncio
from pathlib import Path
from typing import Optional
from pydantic import BaseModel, Field

from config import config
from services.groq_service import groq_service
from services.image_service import image_service
from services.audio_service import audio_service
from services.video_service import video_service
from utils.file_handler import temp_file_handler, cleanup_temp_files


# ============================================================================
# Request/Response Models
# ============================================================================

class GenerateRequest(BaseModel):
    """Request model for unified generation endpoint."""
    culture: str = Field(..., description="Cultural region")
    language: str = Field(..., description="Output language")
    theme: str = Field(..., description="Story theme")
    generate_textual: bool = Field(default=True)
    generate_video: bool = Field(default=False)


class GenerateResponse(BaseModel):
    """Response model for generation endpoint."""
    title: str
    culture: str
    language: str
    story_text: str
    moral: Optional[str] = None
    story_image: Optional[str] = None  # Main display image
    video_image: Optional[str] = None  # Background for video


class VideoGenerateRequest(BaseModel):
    """Request model for video generation."""
    title: str
    culture: str
    language: str
    story_text: str
    video_image: Optional[str] = None
    moral: Optional[str] = None
    enable_captions: bool = Field(default=False)
    voice_style: str = Field(default='storyteller')


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    version: str
    groq_configured: bool
    pollinations_configured: bool
    supported_cultures: list
    supported_languages: list
    story_themes: list


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    cleanup_temp_files()
    cleanup_task = asyncio.create_task(periodic_cleanup())
    yield
    cleanup_task.cancel()
    try:
        await cleanup_task
    except asyncio.CancelledError:
        pass
    cleanup_temp_files()


async def periodic_cleanup():
    """Background task to clean temp files."""
    while True:
        await asyncio.sleep(300)
        cleanup_temp_files()


app = FastAPI(
    title="KathaChitra API",
    description="Cultural Storytelling Platform",
    version="2.1.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# Endpoints
# ============================================================================

@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """Health check endpoint."""
    config_status = config.validate()
    
    return HealthResponse(
        status="healthy" if config_status['valid'] else "degraded",
        version="2.1.0",
        groq_configured=config_status['groq_configured'],
        pollinations_configured=config_status['pollinations_configured'],
        supported_cultures=config.SUPPORTED_CULTURES,
        supported_languages=config.SUPPORTED_LANGUAGES,
        story_themes=config.STORY_THEMES
    )


@app.post("/generate", response_model=GenerateResponse, tags=["Generation"])
async def generate(request: GenerateRequest):
    """
    Generate a story with two images.
    Returns story_image (for display) and video_image (for video background).
    """
    if not request.generate_textual and not request.generate_video:
        raise HTTPException(status_code=400, detail="Select at least one output type")
    
    if not groq_service.is_configured():
        raise HTTPException(status_code=503, detail="Story service not configured")
    
    try:
        print(f"Generating: {request.culture}, {request.language}, {request.theme}")
        
        # Generate story with dual image prompts
        story_data = await groq_service.generate_simple_story(
            culture=request.culture,
            language=request.language,
            theme=request.theme
        )
        
        print(f"Story: {story_data['title']}")
        
        # Generate both images
        story_image = None
        video_image = None
        
        story_prompt = story_data.get('story_image_prompt', '')
        video_prompt = story_data.get('video_image_prompt', '')
        
        if story_prompt or video_prompt:
            print("Generating dual images...")
            story_image, video_image = await image_service.generate_dual_images(
                story_prompt=story_prompt or f"{request.culture} cultural scene",
                video_prompt=video_prompt or f"{request.culture} scenic landscape",
                culture=request.culture
            )
        
        return GenerateResponse(
            title=story_data['title'],
            culture=request.culture,
            language=request.language,
            story_text=story_data['story_text'],
            moral=story_data.get('moral'),
            story_image=story_image,
            video_image=video_image
        )
        
    except Exception as e:
        print(f"Generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Story generation failed: {str(e)}")


@app.post("/generate-video", tags=["Generation"])
async def generate_video(request: VideoGenerateRequest, background_tasks: BackgroundTasks):
    """
    Generate a narrated video with optional captions.
    Uses video_image as background.
    """
    if not request.story_text:
        raise HTTPException(status_code=400, detail="Story text required")
    
    session_dir = temp_file_handler.create_session_dir()
    
    try:
        # Get or generate video background image
        video_image = request.video_image
        
        if not video_image:
            print("No video image, generating...")
            prompt = await groq_service.generate_image_prompt_from_story(
                story_text=request.story_text,
                culture=request.culture
            )
            video_image = await image_service.generate_single_image(
                prompt=prompt,
                culture=request.culture,
                image_type="video"
            )
        
        if not video_image:
            raise HTTPException(status_code=500, detail="Failed to get video image")
        
        # Generate narration
        print(f"Generating narration ({request.language}, voice={request.voice_style})...")
        audio_path = await audio_service.generate_full_narration(
            story_text=request.story_text,
            language=request.language,
            session_dir=session_dir,
            voice_style=request.voice_style
        )
        
        # Create video with optional captions
        print(f"Creating video (captions={request.enable_captions})...")
        video_path = await video_service.create_story_video(
            image_base64=video_image,
            audio_path=audio_path,
            story_text=request.story_text,
            title=request.title,
            session_dir=session_dir,
            enable_captions=request.enable_captions
        )
        
        if not video_path or not video_path.exists():
            raise HTTPException(status_code=500, detail="Failed to create video")
        
        print(f"Video ready: {video_path.stat().st_size} bytes")
        
        def iterfile():
            with open(video_path, 'rb') as f:
                yield from f
        
        background_tasks.add_task(temp_file_handler.cleanup_session, session_dir)
        
        # Sanitize title for filename - use ASCII only to avoid encoding issues
        safe_title = "".join(c if c.isascii() and (c.isalnum() or c in " -_") else "" for c in request.title)[:50]
        if not safe_title.strip():
            safe_title = "cultural_story"
        
        return StreamingResponse(
            iterfile(),
            media_type="video/mp4",
            headers={"Content-Disposition": f'attachment; filename="{safe_title}_story.mp4"'}
        )
        
    except HTTPException:
        temp_file_handler.cleanup_session(session_dir)
        raise
    except Exception as e:
        temp_file_handler.cleanup_session(session_dir)
        print(f"Video error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Video generation failed: {str(e)}")


@app.get("/cultures", tags=["Configuration"])
async def get_cultures():
    return {"cultures": config.SUPPORTED_CULTURES}


@app.get("/languages", tags=["Configuration"])
async def get_languages():
    return {"languages": config.SUPPORTED_LANGUAGES}


@app.get("/themes", tags=["Configuration"])
async def get_themes():
    return {"themes": config.STORY_THEMES}


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"error": "InternalServerError", "message": str(exc) if config.DEBUG else "An error occurred"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=config.HOST, port=config.PORT, reload=config.DEBUG)

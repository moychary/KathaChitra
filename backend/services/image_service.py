"""
KathaChitra Image Service

Handles image generation using Pollinations.ai.
Generates two images per story:
- Story illustration (main display)
- Video background (atmospheric)
"""

import base64
import asyncio
import urllib.parse
import random
from typing import Optional, Tuple
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor

import requests
from PIL import Image

from config import config


class ImageService:
    """
    Image generation engine using Pollinations.ai.
    Creates clean, focused images with simple prompts.
    """
    
    def __init__(self):
        """Initialize image service."""
        self.base_url = "https://image.pollinations.ai/prompt"
        self.timeout = 120
        self.image_width = config.IMAGE_WIDTH
        self.image_height = config.IMAGE_HEIGHT
        self.api_key = config.POLLINATIONS_API_KEY
        self.executor = ThreadPoolExecutor(max_workers=3)
    
    async def generate_dual_images(
        self,
        story_prompt: str,
        video_prompt: str,
        culture: str
    ) -> Tuple[Optional[str], Optional[str]]:
        """
        Generate two images: story illustration and video background.
        
        Args:
            story_prompt: Prompt for main story illustration
            video_prompt: Prompt for video background
            culture: Cultural context
            
        Returns:
            Tuple of (story_image_base64, video_image_base64)
        """
        # Log API key status for debugging
        print(f"Image service API key configured: {bool(self.api_key)}")
        
        # Generate images SEQUENTIALLY to avoid rate limiting
        # (Pollinations may rate limit concurrent requests)
        print("Generating story image...")
        story_image = await self.generate_single_image(story_prompt, culture, "story")
        
        print("Generating video image...")
        video_image = await self.generate_single_image(video_prompt, culture, "video")
        
        return story_image, video_image
    
    async def generate_single_image(
        self,
        prompt: str,
        culture: str,
        image_type: str = "story"
    ) -> Optional[str]:
        """
        Generate a single image with clean, focused prompt.
        
        Args:
            prompt: Simple image prompt (under 50 words)
            culture: Cultural context
            image_type: 'story' or 'video' for logging
            
        Returns:
            Base64 encoded image string or None
        """
        # Keep enhancement minimal to avoid gibberish
        enhanced_prompt = self._enhance_prompt_minimal(prompt, culture)
        
        print(f"Generating {image_type} image...")
        print(f"Prompt: {enhanced_prompt[:100]}...")
        
        # Use random seed for variety
        seed = random.randint(1, 99999)
        
        loop = asyncio.get_event_loop()
        image_bytes = await loop.run_in_executor(
            self.executor,
            self._generate_image_sync,
            enhanced_prompt,
            seed
        )
        
        if image_bytes:
            try:
                img = Image.open(BytesIO(image_bytes))
                
                if img.size != (self.image_width, self.image_height):
                    img = img.resize(
                        (self.image_width, self.image_height),
                        Image.Resampling.LANCZOS
                    )
                
                buffer = BytesIO()
                img.save(buffer, format='PNG')
                base64_img = base64.b64encode(buffer.getvalue()).decode('utf-8')
                
                print(f"{image_type.capitalize()} image generated successfully")
                return base64_img
                
            except Exception as e:
                print(f"Image processing error: {e}")
                return None
        
        return None
    
    def _enhance_prompt_minimal(self, prompt: str, culture: str) -> str:
        """
        Minimal prompt enhancement - only add essential qualifiers.
        Keeps total prompt short to avoid gibberish output.
        """
        # Only add style if not already present
        if "art" not in prompt.lower() and "style" not in prompt.lower():
            return f"{prompt}, {culture} art style, high quality"
        return f"{prompt}, high quality"
    
    def _generate_image_sync(self, prompt: str, seed: int) -> Optional[bytes]:
        """Synchronous image generation with Pollinations.ai."""
        encoded_prompt = urllib.parse.quote(prompt)
        
        url = (
            f"{self.base_url}/{encoded_prompt}"
            f"?width={self.image_width}&height={self.image_height}"
            f"&nologo=true&seed={seed}"
        )
        
        headers = {}
        if self.api_key:
            headers['Authorization'] = f'Bearer {self.api_key}'
        
        try:
            response = requests.get(url, headers=headers, timeout=self.timeout)
            
            if response.status_code == 200 and 'image' in response.headers.get('content-type', ''):
                return response.content
            else:
                print(f"Image generation HTTP {response.status_code}")
                return None
                
        except requests.exceptions.Timeout:
            print(f"Image request timed out")
            return None
        except Exception as e:
            print(f"Image generation error: {str(e)}")
            return None
    
    def is_configured(self) -> bool:
        """Check if image service is properly configured."""
        return True


# Singleton instance
image_service = ImageService()

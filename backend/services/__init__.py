"""
KathaChitra Services Package

Contains all AI service integrations:
- Groq: Text generation and story creation
- Image: Pollinations.ai image generation
- Audio: Text-to-speech narration (edge-tts/gTTS)
- Video: FFmpeg video composition
"""

from .groq_service import GroqService, groq_service
from .image_service import ImageService, image_service
from .audio_service import AudioService, audio_service
from .video_service import VideoService, video_service

__all__ = [
    'GroqService', 'groq_service',
    'ImageService', 'image_service',
    'AudioService', 'audio_service',
    'VideoService', 'video_service'
]

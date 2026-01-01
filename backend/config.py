"""
KathaChitra Configuration Module

Handles environment variables and application settings.
All API keys and configuration are loaded from environment variables.

Simplified for Groq (text) + Pollinations.ai (images) architecture.
"""

import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from .env file in project root
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)


class Config:
    """Application configuration loaded from environment variables."""
    
    # API Keys
    GROQ_API_KEY: str = os.getenv('GROQ_API_KEY', '')
    POLLINATIONS_API_KEY: str = os.getenv('POLLINATIONS_API_KEY', '')
    
    # Server Settings
    HOST: str = os.getenv('HOST', '0.0.0.0')
    PORT: int = int(os.getenv('PORT', '8000'))
    DEBUG: bool = os.getenv('DEBUG', 'false').lower() == 'true'
    
    # AI Model Settings
    GROQ_MODEL: str = 'llama-3.3-70b-versatile'  # Fast and capable
    GROQ_FALLBACK_MODEL: str = 'mixtral-8x7b-32768'  # Fallback option
    
    # Temporary File Settings
    TEMP_DIR: str = '/tmp/kathachitra'
    MAX_TEMP_FILE_AGE: int = 300  # 5 minutes in seconds
    
    # Image Generation Settings (for single story illustration)
    IMAGE_WIDTH: int = 1024
    IMAGE_HEIGHT: int = 576  # 16:9 aspect ratio for video
    
    # Supported Cultures and Languages
    SUPPORTED_CULTURES: list = [
        'Bengali', 'Hindi', 'Tamil', 'Japanese', 'Chinese',
        'Korean', 'African', 'Norse', 'Greek', 'Egyptian',
        'Celtic', 'Native American', 'Mayan', 'Persian', 'Arabic',
        'Russian', 'Irish', 'Scottish', 'Vietnamese', 'Thai'
    ]
    
    SUPPORTED_LANGUAGES: list = [
        # Indian languages
        'English', 'Hindi', 'Bengali', 'Tamil', 'Telugu', 'Kannada', 'Punjabi',
        # European languages
        'Spanish', 'French', 'German', 'Italian', 'Portuguese', 'Dutch', 'Russian'
    ]
    
    STORY_THEMES: list = [
        'myth', 'folklore', 'legend', 'moral tale',
        'creation story', 'hero journey', 'love story',
        'wisdom tale', 'trickster tale', 'nature spirit'
    ]
    
    @classmethod
    def validate(cls) -> dict:
        """Validate configuration and return status."""
        issues = []
        
        if not cls.GROQ_API_KEY:
            issues.append('GROQ_API_KEY not set')
        
        if not cls.POLLINATIONS_API_KEY:
            issues.append('POLLINATIONS_API_KEY not set (image generation may be slower)')
        
        return {
            'valid': len([i for i in issues if 'GROQ' in i]) == 0,
            'issues': issues,
            'groq_configured': bool(cls.GROQ_API_KEY),
            'pollinations_configured': bool(cls.POLLINATIONS_API_KEY)
        }


# Create singleton config instance
config = Config()

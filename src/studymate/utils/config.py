"""
Configuration management for StudyMate application.

Handles environment variables, configuration validation, and default settings.
"""

import os
from typing import Optional, Dict, Any
from dataclasses import dataclass, field
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


@dataclass
class StudyMateSettings:
    """Complete configuration settings for StudyMate application."""
    
    # IBM Watsonx Configuration
    watsonx_api_key: Optional[str] = field(default_factory=lambda: os.getenv('IBM_WATSONX_API_KEY'))
    watsonx_project_id: Optional[str] = field(default_factory=lambda: os.getenv('IBM_WATSONX_PROJECT_ID'))
    watsonx_url: str = field(default_factory=lambda: os.getenv('IBM_WATSONX_URL', 'https://us-south.ml.cloud.ibm.com'))
    
    # Model Configuration
    embedding_model: str = field(default_factory=lambda: os.getenv('EMBEDDING_MODEL', 'all-MiniLM-L6-v2'))
    llm_model: str = field(default_factory=lambda: os.getenv('LLM_MODEL', 'ibm/granite-13b-chat-v2'))
    
    # Text Processing
    chunk_size: int = field(default_factory=lambda: int(os.getenv('CHUNK_SIZE', '500')))
    overlap_size: int = field(default_factory=lambda: int(os.getenv('OVERLAP_SIZE', '100')))
    top_k_chunks: int = field(default_factory=lambda: int(os.getenv('TOP_K_CHUNKS', '5')))
    
    # Generation Parameters
    max_tokens: int = field(default_factory=lambda: int(os.getenv('MAX_TOKENS', '500')))
    temperature: float = field(default_factory=lambda: float(os.getenv('TEMPERATURE', '0.3')))
    batch_size: int = field(default_factory=lambda: int(os.getenv('BATCH_SIZE', '32')))
    
    # Directories
    data_dir: str = field(default_factory=lambda: os.getenv('STUDYMATE_DATA_DIR', 'data'))
    upload_dir: str = field(default_factory=lambda: os.getenv('STUDYMATE_UPLOAD_DIR', 'uploads'))
    
    # Logging
    log_level: str = field(default_factory=lambda: os.getenv('STUDYMATE_LOG_LEVEL', 'INFO'))
    
    def __post_init__(self):
        """Validate configuration after initialization."""
        self.validate()
        self.setup_directories()
        self.setup_logging()
    
    def validate(self):
        """Validate configuration settings."""
        errors = []
        
        # Check required IBM Watsonx settings
        if not self.watsonx_api_key:
            errors.append("IBM_WATSONX_API_KEY is required")
        
        if not self.watsonx_project_id:
            errors.append("IBM_WATSONX_PROJECT_ID is required")
        
        # Validate numeric ranges
        if self.chunk_size <= 0:
            errors.append("CHUNK_SIZE must be positive")
        
        if self.overlap_size < 0:
            errors.append("OVERLAP_SIZE must be non-negative")
        
        if self.overlap_size >= self.chunk_size:
            errors.append("OVERLAP_SIZE must be less than CHUNK_SIZE")
        
        if self.top_k_chunks <= 0:
            errors.append("TOP_K_CHUNKS must be positive")
        
        if self.max_tokens <= 0:
            errors.append("MAX_TOKENS must be positive")
        
        if not (0.0 <= self.temperature <= 2.0):
            errors.append("TEMPERATURE must be between 0.0 and 2.0")
        
        if errors:
            error_msg = "Configuration validation failed:\n" + "\n".join(f"- {error}" for error in errors)
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        logger.info("Configuration validation passed")
    
    def setup_directories(self):
        """Create necessary directories."""
        directories = [self.data_dir, self.upload_dir]
        
        for directory in directories:
            try:
                os.makedirs(directory, exist_ok=True)
                logger.debug(f"Ensured directory exists: {directory}")
            except Exception as e:
                logger.error(f"Failed to create directory {directory}: {str(e)}")
                raise
    
    def setup_logging(self):
        """Configure logging based on settings."""
        log_level = getattr(logging, self.log_level.upper(), logging.INFO)
        
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        logger.info(f"Logging configured at {self.log_level} level")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert settings to dictionary."""
        return {
            'watsonx_api_key': '***' if self.watsonx_api_key else None,  # Hide sensitive data
            'watsonx_project_id': self.watsonx_project_id,
            'watsonx_url': self.watsonx_url,
            'embedding_model': self.embedding_model,
            'llm_model': self.llm_model,
            'chunk_size': self.chunk_size,
            'overlap_size': self.overlap_size,
            'top_k_chunks': self.top_k_chunks,
            'max_tokens': self.max_tokens,
            'temperature': self.temperature,
            'batch_size': self.batch_size,
            'data_dir': self.data_dir,
            'upload_dir': self.upload_dir,
            'log_level': self.log_level
        }
    
    @classmethod
    def from_env_file(cls, env_file: str = '.env') -> 'StudyMateSettings':
        """Load settings from environment file."""
        if os.path.exists(env_file):
            load_dotenv(env_file, override=True)
            logger.info(f"Loaded environment from {env_file}")
        else:
            logger.warning(f"Environment file {env_file} not found, using defaults")
        
        return cls()


# Global settings instance
settings = StudyMateSettings()


def get_settings() -> StudyMateSettings:
    """Get the global settings instance."""
    return settings


def reload_settings(env_file: str = '.env') -> StudyMateSettings:
    """Reload settings from environment file."""
    global settings
    settings = StudyMateSettings.from_env_file(env_file)
    return settings

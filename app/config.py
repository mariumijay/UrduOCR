from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    google_vision_enabled: bool = True
    paddle_ocr_lang: str = 'en'
    ocr_confidence_threshold: float = 0.6
    max_file_size_mb: int = 20
    database_url: str = 'sqlite+aiosqlite:///./ocr.db'
    upload_dir: Path = Path('./data/uploads')
    output_dir: Path = Path('./data/outputs')

    class Config:
        env_file = '.env'

settings = Settings()
settings.upload_dir.mkdir(parents=True, exist_ok=True)
settings.output_dir.mkdir(parents=True, exist_ok=True)

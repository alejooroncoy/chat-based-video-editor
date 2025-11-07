from pydantic import BaseModel
from typing import List
from dotenv import load_dotenv
import os
import json

# Cargar variables de entorno desde .env
load_dotenv()


def parse_cors_origins(value: str) -> List[str]:
    """Parsea CORS_ORIGINS desde string a lista"""
    if not value:
        return ["http://localhost:3000", "http://localhost:3001"]
    
    # Intentar parsear como JSON primero
    try:
        parsed = json.loads(value)
        if isinstance(parsed, list):
            return parsed
    except (json.JSONDecodeError, ValueError):
        pass
    
    # Si no es JSON válido, tratar como cadena separada por comas
    if value.strip():
        return [origin.strip() for origin in value.split(',') if origin.strip()]
    return []


class Settings(BaseModel):
    """Configuración de la aplicación"""
    
    # API
    API_TITLE: str = "Video Editor API"
    API_VERSION: str = "1.0.0"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:3001"]
    
    # LLM
    LLM_PROVIDER: str = "gemini"
    GEMINI_API_KEY: str = ""
    
    # MinIO
    STORAGE_TYPE: str = "minio"
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET_NAME: str = "videos"
    MINIO_SECURE: bool = False
    
    # FFmpeg
    FFMPEG_PATH: str = "ffmpeg"
    
    # Directorios
    UPLOAD_DIR: str = "/tmp/uploads"
    OUTPUT_DIR: str = "/tmp/output"
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    @classmethod
    def from_env(cls) -> "Settings":
        """Crea una instancia de Settings desde variables de entorno"""
        return cls(
            API_TITLE=os.getenv("API_TITLE", "Video Editor API"),
            API_VERSION=os.getenv("API_VERSION", "1.0.0"),
            HOST=os.getenv("HOST", "0.0.0.0"),
            PORT=int(os.getenv("PORT", "8000")),
            CORS_ORIGINS=parse_cors_origins(os.getenv("CORS_ORIGINS", "")),
            LLM_PROVIDER=os.getenv("LLM_PROVIDER", "gemini"),
            GEMINI_API_KEY=os.getenv("GEMINI_API_KEY", ""),
            STORAGE_TYPE=os.getenv("STORAGE_TYPE", "minio"),
            MINIO_ENDPOINT=os.getenv("MINIO_ENDPOINT", "localhost:9000"),
            MINIO_ACCESS_KEY=os.getenv("MINIO_ACCESS_KEY", "minioadmin"),
            MINIO_SECRET_KEY=os.getenv("MINIO_SECRET_KEY", "minioadmin"),
            MINIO_BUCKET_NAME=os.getenv("MINIO_BUCKET_NAME", "videos"),
            MINIO_SECURE=os.getenv("MINIO_SECURE", "false").lower() == "true",
            FFMPEG_PATH=os.getenv("FFMPEG_PATH", "ffmpeg"),
            UPLOAD_DIR=os.getenv("UPLOAD_DIR", "/tmp/uploads"),
            OUTPUT_DIR=os.getenv("OUTPUT_DIR", "/tmp/output"),
            LOG_LEVEL=os.getenv("LOG_LEVEL", "INFO"),
        )


settings = Settings.from_env()


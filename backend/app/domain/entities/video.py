from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class VideoStatus(str, Enum):
    """Estado del video"""
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Video(BaseModel):
    """Entidad de video"""
    id: str = Field(..., description="ID único del video")
    filename: str = Field(..., description="Nombre del archivo")
    original_path: str = Field(..., description="Ruta original en storage")
    processed_path: Optional[str] = Field(None, description="Ruta del video procesado")
    status: VideoStatus = Field(VideoStatus.UPLOADED, description="Estado del video")
    created_at: datetime = Field(default_factory=datetime.now, description="Fecha de creación")
    updated_at: datetime = Field(default_factory=datetime.now, description="Fecha de actualización")
    duration: Optional[float] = Field(None, description="Duración del video en segundos")
    size: Optional[int] = Field(None, description="Tamaño del archivo en bytes")
    
    class Config:
        use_enum_values = True


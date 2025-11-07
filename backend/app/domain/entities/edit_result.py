from pydantic import BaseModel, Field
from typing import Optional, Literal, List, Dict, Any
from datetime import datetime
from app.domain.entities.video import VideoStatus
from app.domain.entities.subtitle_config import SubtitleConfig
from app.domain.entities.edit_command import EditType


class EditResult(BaseModel):
    """Resultado de una edición"""
    id: str = Field(..., description="ID único del resultado")
    video_id: str = Field(..., description="ID del video editado")
    status: VideoStatus = Field(..., description="Estado del procesamiento")
    output_path: Optional[str] = Field(None, description="Ruta del video editado")
    error_message: Optional[str] = Field(None, description="Mensaje de error si falla o mensaje informativo")
    info_message: Optional[str] = Field(None, description="Mensaje informativo sobre capacidades")
    type_response: Literal["informative", "made_change"] = Field(..., description="Tipo de respuesta: informative (solo información) o made_change (cambio realizado)")
    subtitles: Optional[List[SubtitleConfig]] = Field(None, description="Subtítulos usados en esta edición (para recuperarlos en ediciones posteriores)")
    created_at: datetime = Field(default_factory=datetime.now, description="Fecha de creación")
    processing_time: Optional[float] = Field(None, description="Tiempo de procesamiento en segundos")
    # Campos para restauración
    edit_type: Optional[EditType] = Field(None, description="Tipo de edición realizada (para restauración)")
    edit_parameters: Optional[Dict[str, Any]] = Field(None, description="Parámetros de la edición (para restauración)")
    previous_video_path: Optional[str] = Field(None, description="Ruta del video antes de esta edición (para restauración)")
    
    class Config:
        use_enum_values = True


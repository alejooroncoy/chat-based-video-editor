from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
from app.domain.entities.subtitle_config import SubtitleConfig


class EditType(str, Enum):
    """Tipos de edición disponibles"""
    ADD_SUBTITLES = "add_subtitles"
    CHANGE_FONT_STYLE = "change_font_style"
    CHANGE_FONT_SIZE = "change_font_size"
    CHANGE_FONT_COLOR = "change_font_color"
    MODIFY_SUBTITLES = "modify_subtitles"
    CHANGE_VOLUME = "change_volume"
    CHANGE_SATURATION = "change_saturation"
    CHANGE_BRIGHTNESS = "change_brightness"
    CHANGE_CONTRAST = "change_contrast"


class EditCommand(BaseModel):
    """Comando de edición"""
    video_id: str = Field(..., description="ID del video a editar")
    edit_type: EditType = Field(..., description="Tipo de edición")
    subtitles: Optional[List[SubtitleConfig]] = Field(None, description="Lista de subtítulos")
    font_style: Optional[str] = Field(None, description="Nuevo estilo de fuente")
    font_size: Optional[int] = Field(None, ge=10, le=100, description="Nuevo tamaño de fuente")
    font_color: Optional[str] = Field(None, description="Nuevo color de fuente")
    volume: Optional[float] = Field(None, ge=0.0, le=2.0, description="Nivel de volumen (0.0=silencio, 1.0=normal, 2.0=doble)")
    volume_start_time: Optional[float] = Field(None, ge=0.0, description="Tiempo de inicio para cambio de volumen (segundos)")
    volume_end_time: Optional[float] = Field(None, ge=0.0, description="Tiempo de fin para cambio de volumen (segundos)")
    saturation: Optional[float] = Field(None, ge=0.0, le=2.0, description="Nivel de saturación (0.0=sin color, 1.0=normal, 2.0=muy saturado)")
    saturation_start_time: Optional[float] = Field(None, ge=0.0, description="Tiempo de inicio para cambio de saturación (segundos)")
    saturation_end_time: Optional[float] = Field(None, ge=0.0, description="Tiempo de fin para cambio de saturación (segundos)")
    brightness: Optional[float] = Field(None, ge=-1.0, le=1.0, description="Nivel de brillo (-1.0=muy oscuro, 0.0=normal, 1.0=muy brillante)")
    brightness_start_time: Optional[float] = Field(None, ge=0.0, description="Tiempo de inicio para cambio de brillo (segundos)")
    brightness_end_time: Optional[float] = Field(None, ge=0.0, description="Tiempo de fin para cambio de brillo (segundos)")
    contrast: Optional[float] = Field(None, ge=-2.0, le=2.0, description="Nivel de contraste (-2.0=muy bajo, 0.0=normal, 2.0=muy alto)")
    contrast_start_time: Optional[float] = Field(None, ge=0.0, description="Tiempo de inicio para cambio de contraste (segundos)")
    contrast_end_time: Optional[float] = Field(None, ge=0.0, description="Tiempo de fin para cambio de contraste (segundos)")
    user_prompt: str = Field(..., description="Prompt original del usuario")
    info_message: Optional[str] = Field(None, description="Mensaje informativo cuando el usuario pregunta sobre capacidades")
    
    class Config:
        use_enum_values = True


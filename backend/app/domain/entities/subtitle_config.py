from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class FontStyle(str, Enum):
    """Estilos de fuente disponibles"""
    NORMAL = "normal"
    BOLD = "bold"
    ITALIC = "italic"
    BOLD_ITALIC = "bold_italic"


class FontColor(str, Enum):
    """Colores de fuente disponibles"""
    WHITE = "white"
    BLACK = "black"
    RED = "red"
    BLUE = "blue"
    GREEN = "green"
    YELLOW = "yellow"


class SubtitleConfig(BaseModel):
    """Configuración de subtítulos"""
    text: str = Field(..., description="Texto del subtítulo")
    start_time: float = Field(..., ge=0, description="Tiempo de inicio en segundos")
    end_time: float = Field(..., ge=0, description="Tiempo de fin en segundos")
    font_size: int = Field(24, ge=10, le=100, description="Tamaño de fuente")
    font_style: FontStyle = Field(FontStyle.NORMAL, description="Estilo de fuente")
    font_color: FontColor = Field(FontColor.WHITE, description="Color de fuente")
    position_x: Optional[int] = Field(None, description="Posición X (centro por defecto)")
    position_y: Optional[int] = Field(None, description="Posición Y (abajo por defecto)")
    
    class Config:
        use_enum_values = True


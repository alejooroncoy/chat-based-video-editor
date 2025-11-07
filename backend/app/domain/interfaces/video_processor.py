from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.entities.subtitle_config import SubtitleConfig
from app.domain.entities.edit_result import EditResult


class IVideoProcessor(ABC):
    """Interfaz para procesadores de video"""
    
    @abstractmethod
    async def add_subtitles(
        self,
        video_path: str,
        subtitles: List[SubtitleConfig],
        output_path: str
    ) -> EditResult:
        """Agrega subtítulos a un video"""
        pass
    
    @abstractmethod
    async def modify_subtitles(
        self,
        video_path: str,
        subtitles: List[SubtitleConfig],
        output_path: str
    ) -> EditResult:
        """Modifica subtítulos existentes en un video"""
        pass
    
    @abstractmethod
    async def get_video_info(self, video_path: str) -> dict:
        """Obtiene información del video (duración, resolución, etc.)"""
        pass
    
    @abstractmethod
    async def change_volume(
        self,
        video_path: str,
        volume: float,
        start_time: Optional[float] = None,
        end_time: Optional[float] = None,
        output_path: str = None
    ) -> EditResult:
        """Cambia el volumen del audio del video"""
        pass
    
    @abstractmethod
    async def change_saturation(
        self,
        video_path: str,
        saturation: float,
        start_time: Optional[float] = None,
        end_time: Optional[float] = None,
        output_path: str = None
    ) -> EditResult:
        """Cambia la saturación del video"""
        pass
    
    @abstractmethod
    async def change_brightness(
        self,
        video_path: str,
        brightness: float,
        start_time: Optional[float] = None,
        end_time: Optional[float] = None,
        output_path: str = None
    ) -> EditResult:
        """Cambia el brillo del video"""
        pass
    
    @abstractmethod
    async def change_contrast(
        self,
        video_path: str,
        contrast: float,
        start_time: Optional[float] = None,
        end_time: Optional[float] = None,
        output_path: str = None
    ) -> EditResult:
        """Cambia el contraste del video"""
        pass


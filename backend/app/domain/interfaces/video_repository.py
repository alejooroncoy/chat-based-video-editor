from abc import ABC, abstractmethod
from typing import Optional, List
from app.domain.entities.video import Video


class IVideoRepository(ABC):
    """Interfaz para repositorio de videos"""
    
    @abstractmethod
    async def save(self, video: Video) -> Video:
        """Guarda un video"""
        pass
    
    @abstractmethod
    async def get_by_id(self, video_id: str) -> Optional[Video]:
        """Obtiene un video por ID"""
        pass
    
    @abstractmethod
    async def get_all(self) -> List[Video]:
        """Obtiene todos los videos"""
        pass
    
    @abstractmethod
    async def update(self, video: Video) -> Video:
        """Actualiza un video"""
        pass
    
    @abstractmethod
    async def delete(self, video_id: str) -> bool:
        """Elimina un video"""
        pass
    
    @abstractmethod
    async def upload_file(self, file_path: str, object_name: str) -> str:
        """Sube un archivo y retorna la ruta"""
        pass
    
    @abstractmethod
    async def download_file(self, object_name: str, destination_path: str) -> str:
        """Descarga un archivo y retorna la ruta local"""
        pass
    
    @abstractmethod
    async def get_public_url(self, object_name: str, expires_in_seconds: int = 3600) -> str:
        """Obtiene una URL pública temporal para un archivo"""
        pass


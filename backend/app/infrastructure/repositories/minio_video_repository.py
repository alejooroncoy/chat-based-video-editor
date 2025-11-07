from typing import Optional, List
from app.domain.entities.video import Video
from app.domain.interfaces.video_repository import IVideoRepository
from app.infrastructure.storage.minio_client import MinIOClient
from app.core.exceptions import VideoNotFoundException, StorageException
import os
import uuid
from datetime import datetime


class MinIOVideoRepository(IVideoRepository):
    """Implementación del repositorio de videos usando MinIO"""
    
    def __init__(self):
        self._minio_client = MinIOClient()
        self._videos: dict = {}  # En memoria por ahora, se puede cambiar por DB
    
    async def save(self, video: Video) -> Video:
        """Guarda un video"""
        if not video.id:
            video.id = str(uuid.uuid4())
        
        video.updated_at = datetime.now()
        self._videos[video.id] = video
        return video
    
    async def get_by_id(self, video_id: str) -> Optional[Video]:
        """Obtiene un video por ID"""
        return self._videos.get(video_id)
    
    async def get_all(self) -> List[Video]:
        """Obtiene todos los videos"""
        return list(self._videos.values())
    
    async def update(self, video: Video) -> Video:
        """Actualiza un video"""
        if video.id not in self._videos:
            raise VideoNotFoundException(f"Video no encontrado: {video.id}")
        
        video.updated_at = datetime.now()
        self._videos[video.id] = video
        return video
    
    async def delete(self, video_id: str) -> bool:
        """Elimina un video"""
        if video_id not in self._videos:
            return False
        
        video = self._videos[video_id]
        
        # Eliminar archivo de MinIO si existe
        if video.original_path:
            try:
                object_name = video.original_path.split("/", 1)[1] if "/" in video.original_path else video.original_path
                self._minio_client.delete_file(object_name)
            except Exception:
                pass  # Ignorar errores al eliminar
        
        del self._videos[video_id]
        return True
    
    async def upload_file(self, file_path: str, object_name: str) -> str:
        """Sube un archivo y retorna la ruta"""
        try:
            return self._minio_client.upload_file(file_path, object_name)
        except Exception as e:
            raise StorageException(f"Error al subir archivo: {str(e)}")
    
    async def download_file(self, object_name: str, destination_path: str) -> str:
        """Descarga un archivo y retorna la ruta local"""
        try:
            return self._minio_client.download_file(object_name, destination_path)
        except Exception as e:
            raise StorageException(f"Error al descargar archivo: {str(e)}")
    
    async def get_public_url(self, object_name: str, expires_in_seconds: int = 3600) -> str:
        """Obtiene una URL pública temporal para un archivo"""
        try:
            # El object_name que recibimos ya es el correcto (sin el bucket)
            # porque en _get_video_response ya se extrajo del formato "bucket/object_name"
            # Solo necesitamos pasarlo directamente a MinIOClient
            return self._minio_client.get_file_url(object_name, expires_in_seconds)
        except Exception as e:
            raise StorageException(f"Error al generar URL pública: {str(e)}")


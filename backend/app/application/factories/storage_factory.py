from typing import Optional
from app.domain.interfaces.video_repository import IVideoRepository
from app.core.config import settings


class StorageFactory:
    """Factory para crear repositorios de almacenamiento"""
    
    @staticmethod
    def create_repository(storage_type: Optional[str] = None) -> IVideoRepository:
        """
        Crea un repositorio de almacenamiento según el tipo especificado.
        Si no se especifica, usa el configurado en settings.
        """
        storage = storage_type or settings.STORAGE_TYPE
        
        if storage == "minio":
            from app.infrastructure.repositories.minio_video_repository import MinIOVideoRepository
            return MinIOVideoRepository()
        else:
            raise ValueError(f"Tipo de almacenamiento no soportado: {storage}")


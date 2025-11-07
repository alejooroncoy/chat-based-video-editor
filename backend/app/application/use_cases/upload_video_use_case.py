from app.domain.entities.video import Video, VideoStatus
from app.domain.interfaces.video_repository import IVideoRepository
from app.domain.interfaces.video_processor import IVideoProcessor
from app.core.exceptions import VideoEditorException
import os
import uuid
from datetime import datetime


class UploadVideoUseCase:
    """Caso de uso para subir un video"""
    
    def __init__(
        self,
        video_repository: IVideoRepository,
        video_processor: IVideoProcessor
    ):
        self._video_repository = video_repository
        self._video_processor = video_processor
    
    async def execute(self, file_path: str, filename: str) -> Video:
        """Ejecuta el caso de uso de subir video"""
        if not os.path.exists(file_path):
            raise VideoEditorException(f"El archivo no existe: {file_path}")
        
        try:
            # Obtener información del video
            video_info = await self._video_processor.get_video_info(file_path)
            
            # Crear entidad Video
            video_id = str(uuid.uuid4())
            video = Video(
                id=video_id,
                filename=filename,
                original_path="",  # Se actualizará después
                status=VideoStatus.UPLOADED,
                duration=video_info.get("duration"),
                size=video_info.get("size")
            )
            
            # Subir archivo a storage
            object_name = f"videos/{video_id}/{filename}"
            storage_path = await self._video_repository.upload_file(file_path, object_name)
            video.original_path = storage_path
            
            # Guardar video
            saved_video = await self._video_repository.save(video)
            
            return saved_video
            
        except Exception as e:
            raise VideoEditorException(f"Error al subir video: {str(e)}")


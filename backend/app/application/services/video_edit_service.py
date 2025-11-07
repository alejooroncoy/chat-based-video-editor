from app.domain.entities.video import Video
from app.domain.entities.edit_result import EditResult
from app.application.use_cases.upload_video_use_case import UploadVideoUseCase
from app.application.use_cases.edit_video_use_case import EditVideoUseCase
from app.core.exceptions import VideoEditorException


class VideoEditService:
    """Servicio de aplicación para edición de videos"""
    
    def __init__(
        self,
        upload_use_case: UploadVideoUseCase,
        edit_use_case: EditVideoUseCase
    ):
        self._upload_use_case = upload_use_case
        self._edit_use_case = edit_use_case
    
    async def upload_video(self, file_path: str, filename: str) -> Video:
        """Sube un video"""
        try:
            return await self._upload_use_case.execute(file_path, filename)
        except Exception as e:
            raise VideoEditorException(f"Error en servicio de upload: {str(e)}")
    
    async def edit_video(self, video_id: str, user_prompt: str) -> EditResult:
        """Edita un video según el prompt del usuario"""
        try:
            return await self._edit_use_case.execute(video_id, user_prompt)
        except Exception as e:
            raise VideoEditorException(f"Error en servicio de edición: {str(e)}")


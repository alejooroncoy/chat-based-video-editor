from typing import Dict, Any
import uuid
from datetime import datetime
from app.domain.interfaces.video_repository import IVideoRepository
from app.domain.interfaces.edit_repository import IEditRepository
from app.application.handlers.edit_handler import IEditHandler
from app.domain.entities.video import VideoStatus
from app.domain.entities.edit_result import EditResult


class SaveResultHandler(IEditHandler):
    """Handler para guardar el resultado de la edición"""
    
    def __init__(
        self,
        video_repository: IVideoRepository,
        edit_repository: IEditRepository
    ):
        super().__init__()
        self._video_repository = video_repository
        self._edit_repository = edit_repository
    
    async def handle(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Guarda el resultado de la edición"""
        if context.get("error") or not context.get("executed"):
            return await super().handle(context)
        
        # Si es una respuesta informativa, crear un EditResult especial
        if context.get("is_info"):
            video_id = context.get("video_id")
            info_message = context.get("info_message", "Información sobre capacidades del sistema")
            
            edit_result = EditResult(
                id=str(uuid.uuid4()),
                video_id=video_id,
                status=VideoStatus.COMPLETED.value,
                output_path=None,
                error_message=None,
                info_message=info_message,
                type_response="informative",
                created_at=datetime.now(),
                processing_time=0.0
            )
            
            saved_result = await self._edit_repository.save(edit_result)
            context["saved_result"] = saved_result
            context["saved"] = True
            return await super().handle(context)
        
        edit_result = context.get("edit_result")
        output_path = context.get("output_path")
        video_id = context.get("video_id")
        
        if not edit_result or not output_path:
            context["error"] = "No hay resultado de edición para guardar"
            context["saved"] = False
            return await super().handle(context)
        
        try:
            # Guardar resultado de edición
            saved_result = await self._edit_repository.save(edit_result)
            
            # Si la edición fue exitosa, actualizar el video
            if edit_result.status == VideoStatus.COMPLETED.value:
                video = await self._video_repository.get_by_id(video_id)
                if video:
                    # Subir video editado al storage
                    object_name = f"videos/{video_id}/edited_{saved_result.id}.mp4"
                    processed_path = await self._video_repository.upload_file(
                        file_path=output_path,
                        object_name=object_name
                    )
                    video.processed_path = processed_path
                    await self._video_repository.update(video)
            
            context["saved_result"] = saved_result
            context["saved"] = True
        except Exception as e:
            context["error"] = f"Error al guardar resultado: {str(e)}"
            context["saved"] = False
        
        return await super().handle(context)


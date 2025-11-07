from app.domain.entities.edit_command import EditCommand, EditType
from app.domain.entities.edit_result import EditResult
from app.domain.entities.video import VideoStatus
from app.application.strategies.edit_strategy import IEditStrategy
from app.domain.interfaces.video_processor import IVideoProcessor
import uuid
from datetime import datetime


class BrightnessStrategy(IEditStrategy):
    """Estrategia para cambiar el brillo del video"""
    
    def __init__(self, video_processor: IVideoProcessor):
        self._video_processor = video_processor
    
    async def execute(self, command: EditCommand, video_path: str, output_path: str) -> EditResult:
        """Ejecuta el cambio de brillo"""
        try:
            if command.brightness is None:
                raise ValueError("Se requiere el nivel de brillo")
            
            await self._video_processor.change_brightness(
                video_path=video_path,
                brightness=command.brightness,
                start_time=command.brightness_start_time,
                end_time=command.brightness_end_time,
                output_path=output_path
            )
            
            return EditResult(
                id=str(uuid.uuid4()),
                video_id=command.video_id,
                status=VideoStatus.COMPLETED,
                output_path=output_path,
                info_message=command.info_message,
                type_response="made_change",
                created_at=datetime.now(),
                edit_type=EditType.CHANGE_BRIGHTNESS,
                edit_parameters={
                    "brightness": command.brightness,
                    "start_time": command.brightness_start_time,
                    "end_time": command.brightness_end_time
                },
                previous_video_path=video_path
            )
        except Exception as e:
            return EditResult(
                id=str(uuid.uuid4()),
                video_id=command.video_id,
                status=VideoStatus.FAILED,
                error_message=str(e),
                type_response="made_change",
                created_at=datetime.now()
            )
    
    def can_handle(self, edit_type: str) -> bool:
        """Verifica si puede manejar el tipo de edición"""
        return edit_type == EditType.CHANGE_BRIGHTNESS


from typing import List
from app.domain.entities.edit_command import EditCommand, EditType
from app.domain.entities.edit_result import EditResult
from app.domain.entities.video import VideoStatus
from app.domain.interfaces.video_processor import IVideoProcessor
from app.application.strategies.edit_strategy import IEditStrategy
import uuid
from datetime import datetime


class SubtitleStrategy(IEditStrategy):
    """Estrategia para agregar o modificar subtítulos"""
    
    def __init__(self, video_processor: IVideoProcessor):
        self._video_processor = video_processor
    
    async def execute(self, command: EditCommand, video_path: str, output_path: str) -> EditResult:
        """Ejecuta la adición o modificación de subtítulos"""
        try:
            if command.edit_type == EditType.ADD_SUBTITLES:
                result = await self._video_processor.add_subtitles(
                    video_path=video_path,
                    subtitles=command.subtitles or [],
                    output_path=output_path
                )
            elif command.edit_type == EditType.MODIFY_SUBTITLES:
                result = await self._video_processor.modify_subtitles(
                    video_path=video_path,
                    subtitles=command.subtitles or [],
                    output_path=output_path
                )
            else:
                raise ValueError(f"Tipo de edición no soportado: {command.edit_type}")
            
            return EditResult(
                id=str(uuid.uuid4()),
                video_id=command.video_id,
                status=VideoStatus.COMPLETED,
                output_path=output_path,
                info_message=command.info_message,
                type_response="made_change",
                subtitles=command.subtitles,  # Guardar subtítulos para recuperarlos después
                created_at=datetime.now(),
                edit_type=command.edit_type,
                edit_parameters={
                    "subtitles_count": len(command.subtitles) if command.subtitles else 0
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
        return edit_type in [EditType.ADD_SUBTITLES, EditType.MODIFY_SUBTITLES]


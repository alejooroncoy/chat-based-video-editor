from app.domain.entities.edit_command import EditCommand, EditType
from app.domain.entities.edit_result import EditResult
from app.domain.entities.video import VideoStatus
from app.domain.entities.subtitle_config import FontStyle
from app.application.strategies.subtitle_strategy import SubtitleStrategy
from app.application.strategies.edit_strategy import IEditStrategy
from app.domain.interfaces.video_processor import IVideoProcessor
import uuid
from datetime import datetime


class FontStyleStrategy(IEditStrategy):
    """Estrategia para cambiar el estilo de fuente de los subtítulos"""
    
    def __init__(self, video_processor: IVideoProcessor):
        self._video_processor = video_processor
    
    async def execute(self, command: EditCommand, video_path: str, output_path: str) -> EditResult:
        """Ejecuta el cambio de estilo de fuente"""
        try:
            # Si hay subtítulos, actualizar su estilo
            if command.subtitles:
                for subtitle in command.subtitles:
                    if command.font_style:
                        subtitle.font_style = FontStyle(command.font_style)
                
                result = await self._video_processor.modify_subtitles(
                    video_path=video_path,
                    subtitles=command.subtitles,
                    output_path=output_path
                )
            else:
                raise ValueError("No hay subtítulos para modificar el estilo")
            
            return EditResult(
                id=str(uuid.uuid4()),
                video_id=command.video_id,
                status=VideoStatus.COMPLETED,
                output_path=output_path,
                info_message=command.info_message,
                type_response="made_change",
                subtitles=command.subtitles,  # Guardar subtítulos para recuperarlos después
                created_at=datetime.now(),
                edit_type=EditType.CHANGE_FONT_STYLE,
                edit_parameters={
                    "font_style": command.font_style,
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
        return edit_type == EditType.CHANGE_FONT_STYLE


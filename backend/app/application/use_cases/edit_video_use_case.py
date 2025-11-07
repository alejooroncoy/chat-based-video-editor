from typing import Dict, Any
import logging
from app.domain.entities.edit_result import EditResult
from app.domain.interfaces.video_repository import IVideoRepository
from app.domain.interfaces.edit_repository import IEditRepository
from app.application.handlers.parse_command_handler import ParseCommandHandler
from app.application.handlers.validate_command_handler import ValidateCommandHandler
from app.application.handlers.execute_edit_handler import ExecuteEditHandler
from app.application.handlers.save_result_handler import SaveResultHandler
from app.application.factories.video_editor_factory import VideoEditorFactory
from app.core.config import settings
from app.core.exceptions import VideoEditorException, VideoNotFoundException
import os
import tempfile

logger = logging.getLogger(__name__)


class EditVideoUseCase:
    """Caso de uso para editar un video"""
    
    def __init__(
        self,
        video_repository: IVideoRepository,
        edit_repository: IEditRepository,
        video_editor_factory: VideoEditorFactory,
        llm_provider
    ):
        self._video_repository = video_repository
        self._edit_repository = edit_repository
        self._video_editor_factory = video_editor_factory
        self._llm_provider = llm_provider
        logger.debug("EditVideoUseCase inicializado")
    
    async def execute(self, video_id: str, user_prompt: str) -> EditResult:
        """Ejecuta el caso de uso de editar video"""
        logger.info(f"[EditUseCase] Iniciando edición de video. video_id: {video_id}, prompt: {user_prompt[:50]}...")
        
        # Obtener video
        logger.debug(f"[EditUseCase] Obteniendo video {video_id} del repositorio...")
        video = await self._video_repository.get_by_id(video_id)
        if not video:
            logger.error(f"[EditUseCase] Video no encontrado: {video_id}")
            raise VideoNotFoundException(f"Video no encontrado: {video_id}")
        
        logger.info(f"[EditUseCase] Video encontrado: {video.filename}")
        
        # Descargar video a archivo temporal
        temp_dir = tempfile.mkdtemp()
        video_path = os.path.join(temp_dir, video.filename)
        logger.debug(f"[EditUseCase] Directorio temporal creado: {temp_dir}")
        
        try:
            # Obtener ediciones previas para tener contexto
            logger.debug(f"[EditUseCase] Obteniendo ediciones previas para video {video_id}...")
            previous_edits = await self._edit_repository.get_by_video_id(video_id)
            logger.info(f"[EditUseCase] Encontradas {len(previous_edits)} ediciones previas")
            
            # Usar video procesado si existe, sino usar el original
            video_to_use = video.processed_path if video.processed_path else video.original_path
            object_name = video_to_use.split("/", 1)[1] if "/" in video_to_use else video_to_use
            logger.info(f"[EditUseCase] Descargando video desde storage: {object_name} (procesado: {bool(video.processed_path)})")
            await self._video_repository.download_file(object_name, video_path)
            logger.info(f"[EditUseCase] Video descargado exitosamente a: {video_path}")
            
            # Obtener información del video
            logger.debug("[EditUseCase] Obteniendo información del video...")
            video_processor = self._video_editor_factory._video_processor
            video_info = await video_processor.get_video_info(video_path)
            logger.info(f"[EditUseCase] Información del video obtenida: duración={video_info.get('duration', 'N/A')}s")
            
            # Si hay video procesado, recuperar los subtítulos de la última edición exitosa
            existing_subtitles = []
            if video.processed_path and previous_edits:
                # Buscar la última edición que tenga subtítulos guardados
                # Ordenar por fecha de creación descendente
                sorted_edits = sorted(previous_edits, key=lambda x: x.created_at, reverse=True)
                for edit in sorted_edits:
                    # Solo considerar ediciones que hicieron cambios y tienen subtítulos
                    if edit.type_response == "made_change" and edit.subtitles:
                        existing_subtitles = edit.subtitles
                        logger.info(f"[EditUseCase] Subtítulos recuperados de edición previa: {len(existing_subtitles)} subtítulos")
                        break
            
            # Construir cadena de handlers
            logger.debug("[EditUseCase] Construyendo cadena de handlers...")
            parse_handler = ParseCommandHandler(self._llm_provider)
            validate_handler = ValidateCommandHandler()
            execute_handler = ExecuteEditHandler(self._video_editor_factory)
            save_handler = SaveResultHandler(self._video_repository, self._edit_repository)
            
            parse_handler.set_next(validate_handler).set_next(execute_handler).set_next(save_handler)
            logger.debug("[EditUseCase] Cadena de handlers construida")
            
            # Ejecutar cadena
            context: Dict[str, Any] = {
                "video_id": video_id,
                "user_prompt": user_prompt,
                "video_path": video_path,
                "video_info": video_info,
                "output_dir": settings.OUTPUT_DIR,
                "previous_edits": previous_edits,
                "existing_subtitles": existing_subtitles
            }
            
            logger.info("[EditUseCase] Ejecutando cadena de handlers...")
            result_context = await parse_handler.handle(context)
            logger.info("[EditUseCase] Cadena de handlers ejecutada")
            
            if result_context.get("error"):
                error_msg = result_context["error"]
                logger.error(f"[EditUseCase] Error en la cadena de handlers: {error_msg}")
                raise VideoEditorException(error_msg)
            
            saved_result = result_context.get("saved_result")
            logger.info(f"[EditUseCase] Edición completada exitosamente. Result ID: {saved_result.id if saved_result else 'N/A'}")
            return saved_result
            
        except Exception as e:
            logger.error(f"[EditUseCase] Error al editar video: {str(e)}", exc_info=True)
            raise VideoEditorException(f"Error al editar video: {str(e)}")
        finally:
            # Limpiar archivos temporales
            logger.debug(f"[EditUseCase] Limpiando archivos temporales...")
            if os.path.exists(video_path):
                os.remove(video_path)
                logger.debug(f"[EditUseCase] Archivo temporal eliminado: {video_path}")
            if os.path.exists(temp_dir):
                os.rmdir(temp_dir)
                logger.debug(f"[EditUseCase] Directorio temporal eliminado: {temp_dir}")


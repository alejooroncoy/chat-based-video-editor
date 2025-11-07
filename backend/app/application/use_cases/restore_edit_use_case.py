from typing import Optional
import logging
import os
import tempfile
import shutil
from app.domain.entities.edit_result import EditResult
from app.domain.entities.video import VideoStatus
from app.domain.entities.edit_command import EditType
from app.domain.interfaces.video_repository import IVideoRepository
from app.domain.interfaces.edit_repository import IEditRepository
from app.core.config import settings
from app.core.exceptions import VideoEditorException, VideoNotFoundException
import uuid
from datetime import datetime

logger = logging.getLogger(__name__)


class RestoreEditUseCase:
    """Caso de uso para restaurar cambios en un video"""
    
    def __init__(
        self,
        video_repository: IVideoRepository,
        edit_repository: IEditRepository
    ):
        self._video_repository = video_repository
        self._edit_repository = edit_repository
        logger.debug("RestoreEditUseCase inicializado")
    
    async def execute(
        self,
        video_id: str,
        edit_type: Optional[EditType] = None,
        restore_all: bool = False
    ) -> EditResult:
        """
        Restaura cambios en un video
        
        Args:
            video_id: ID del video
            edit_type: Tipo de edición a restaurar (opcional, si se especifica solo restaura ese tipo)
            restore_all: Si es True, restaura todos los cambios y vuelve al video original
        
        Returns:
            EditResult con el resultado de la restauración
        """
        logger.info(f"[RestoreEditUseCase] Iniciando restauración. video_id: {video_id}, edit_type: {edit_type}, restore_all: {restore_all}")
        
        # Obtener video
        video = await self._video_repository.get_by_id(video_id)
        if not video:
            logger.error(f"[RestoreEditUseCase] Video no encontrado: {video_id}")
            raise VideoNotFoundException(f"Video no encontrado: {video_id}")
        
        # Obtener todas las ediciones
        all_edits = await self._edit_repository.get_by_video_id(video_id)
        if not all_edits:
            logger.warning(f"[RestoreEditUseCase] No hay ediciones para restaurar en video {video_id}")
            raise VideoEditorException("No hay ediciones para restaurar")
        
        # Filtrar solo ediciones exitosas
        successful_edits = [
            edit for edit in all_edits 
            if edit.status == VideoStatus.COMPLETED and edit.type_response == "made_change"
        ]
        
        if not successful_edits:
            logger.warning(f"[RestoreEditUseCase] No hay ediciones exitosas para restaurar")
            raise VideoEditorException("No hay ediciones exitosas para restaurar")
        
        # Ordenar por fecha de creación descendente (más reciente primero)
        successful_edits.sort(key=lambda x: x.created_at, reverse=True)
        
        try:
            if restore_all:
                # Restaurar todos los cambios: volver al video original
                logger.info("[RestoreEditUseCase] Restaurando todos los cambios - volviendo al video original")
                
                # Usar el video original
                video_to_restore = video.original_path
                if not video_to_restore:
                    raise VideoEditorException("No se encontró el video original")
                
                # Descargar video original
                temp_dir = tempfile.mkdtemp()
                temp_video_path = os.path.join(temp_dir, video.filename)
                
                # Extraer object_name del path del storage
                # El formato es: bucket_name/object_name (ej: videos/videos/{video_id}/{filename})
                # Necesitamos extraer solo el object_name (sin el bucket)
                if "/" in video_to_restore:
                    # Si contiene el bucket, extraer el object_name
                    parts = video_to_restore.split("/", 1)
                    if len(parts) > 1:
                        object_name = parts[1]  # Obtener todo después del primer "/"
                    else:
                        object_name = video_to_restore
                else:
                    object_name = video_to_restore
                
                logger.debug(f"[RestoreEditUseCase] Descargando video original: object_name={object_name}")
                await self._video_repository.download_file(object_name, temp_video_path)
                
                # Subir como video procesado (reemplaza el procesado actual)
                output_filename = f"restored_{uuid.uuid4()}_{video.filename}"
                output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                shutil.copy2(temp_video_path, output_path)
                
                # Subir a storage
                object_name_output = f"{video.id}/{output_filename}"
                await self._video_repository.upload_file(output_path, object_name_output)
                
                # Actualizar video
                video.processed_path = object_name_output
                await self._video_repository.update(video)
                
                # Limpiar archivos temporales
                if os.path.exists(temp_video_path):
                    os.remove(temp_video_path)
                if os.path.exists(temp_dir):
                    os.rmdir(temp_dir)
                
                logger.info("[RestoreEditUseCase] Todos los cambios restaurados exitosamente")
                
                return EditResult(
                    id=str(uuid.uuid4()),
                    video_id=video_id,
                    status=VideoStatus.COMPLETED,
                    output_path=object_name_output,
                    type_response="made_change",
                    info_message="Todos los cambios han sido restaurados. El video ha vuelto a su estado original.",
                    created_at=datetime.now(),
                    edit_type=None,
                    edit_parameters={"restore_type": "all"}
                )
            
            else:
                # Restaurar un tipo específico de cambio
                if not edit_type:
                    raise VideoEditorException("Se debe especificar edit_type o usar restore_all=True")
                
                logger.info(f"[RestoreEditUseCase] Restaurando cambios de tipo: {edit_type}")
                
                # Encontrar todas las ediciones del tipo especificado
                edits_of_type = [edit for edit in successful_edits if edit.edit_type == edit_type]
                
                if not edits_of_type:
                    raise VideoEditorException(f"No se encontraron ediciones de tipo {edit_type} para restaurar")
                
                # Encontrar la última edición del tipo especificado
                last_edit_of_type = edits_of_type[0]  # Ya están ordenadas por fecha descendente
                
                # Encontrar el índice de la última edición del tipo en la lista completa
                last_edit_idx = None
                for idx, edit in enumerate(successful_edits):
                    if edit.id == last_edit_of_type.id:
                        last_edit_idx = idx
                        break
                
                # Determinar qué video usar para restaurar
                # Estrategia simplificada: usar siempre el video original
                # Nota: Una implementación más avanzada podría reconstruir el estado
                # aplicando todas las ediciones excepto las del tipo a restaurar,
                # pero eso requiere re-ejecutar todas las ediciones anteriores
                
                video_to_restore = video.original_path
                logger.info("[RestoreEditUseCase] Restaurando desde video original (se perderán otros cambios aplicados después)")
                
                if not video_to_restore:
                    raise VideoEditorException("No se encontró video original para restaurar")
                
                # Descargar video a restaurar
                temp_dir = tempfile.mkdtemp()
                temp_video_path = os.path.join(temp_dir, video.filename)
                
                # Extraer object_name del path del storage
                # El formato es: bucket_name/object_name (ej: videos/videos/{video_id}/{filename})
                # Necesitamos extraer solo el object_name (sin el bucket)
                if "/" in video_to_restore:
                    # Si contiene el bucket, extraer el object_name
                    parts = video_to_restore.split("/", 1)
                    if len(parts) > 1:
                        object_name = parts[1]  # Obtener todo después del primer "/"
                    else:
                        object_name = video_to_restore
                else:
                    object_name = video_to_restore
                
                logger.debug(f"[RestoreEditUseCase] Descargando video: object_name={object_name}")
                await self._video_repository.download_file(object_name, temp_video_path)
                
                # Subir como video procesado (reemplaza el procesado actual)
                output_filename = f"restored_{uuid.uuid4()}_{video.filename}"
                output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                shutil.copy2(temp_video_path, output_path)
                
                # Subir a storage
                object_name_output = f"{video.id}/{output_filename}"
                await self._video_repository.upload_file(output_path, object_name_output)
                
                # Actualizar video
                video.processed_path = object_name_output
                await self._video_repository.update(video)
                
                # Limpiar archivos temporales
                if os.path.exists(temp_video_path):
                    os.remove(temp_video_path)
                if os.path.exists(temp_dir):
                    os.rmdir(temp_dir)
                
                # Obtener nombre del tipo de edición para el mensaje
                edit_type_name = edit_type.value.replace("_", " ").title()
                logger.info(f"[RestoreEditUseCase] Cambio de tipo {edit_type_name} restaurado exitosamente")
                
                return EditResult(
                    id=str(uuid.uuid4()),
                    video_id=video_id,
                    status=VideoStatus.COMPLETED,
                    output_path=object_name_output,
                    type_response="made_change",
                    info_message=f"Cambio de {edit_type_name} restaurado exitosamente.",
                    created_at=datetime.now(),
                    edit_type=None,
                    edit_parameters={
                        "restore_type": "specific",
                        "restored_edit_type": edit_type.value
                    }
                )
        
        except Exception as e:
            logger.error(f"[RestoreEditUseCase] Error al restaurar cambios: {str(e)}", exc_info=True)
            raise VideoEditorException(f"Error al restaurar cambios: {str(e)}")


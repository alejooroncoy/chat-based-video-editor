from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from typing import List
import os
import tempfile
import traceback
from app.domain.entities.video import Video
from app.domain.entities.edit_result import EditResult
from app.core.dependencies import (
    get_video_repository,
    get_edit_repository,
    get_llm_provider,
    get_video_processor,
    get_video_editor_factory
)
from app.application.use_cases.upload_video_use_case import UploadVideoUseCase
from app.application.use_cases.edit_video_use_case import EditVideoUseCase
from app.application.use_cases.restore_edit_use_case import RestoreEditUseCase
from app.domain.entities.edit_command import EditType
from app.core.exceptions import VideoNotFoundException, VideoEditorException
from app.core.logging import get_logger
from pydantic import BaseModel
from app.domain.interfaces.video_repository import IVideoRepository
from app.domain.interfaces.edit_repository import IEditRepository
from typing import Optional

api_router = APIRouter()
logger = get_logger(__name__)


class EditRequest(BaseModel):
    video_id: str
    user_prompt: str


class VideoResponse(Video):
    """Modelo de respuesta de video con URLs públicas"""
    original_url: Optional[str] = None
    processed_url: Optional[str] = None


async def _get_video_response(video: Video, video_repository: IVideoRepository) -> VideoResponse:
    """Convierte un Video en VideoResponse con URLs públicas"""
    response = VideoResponse(**video.model_dump())
    
    # Generar URL pública para el video original
    if video.original_path:
        try:
            # Extraer el nombre del objeto del path (formato: bucket/object_name)
            object_name = video.original_path.split("/", 1)[1] if "/" in video.original_path else video.original_path
            logger.debug(f"Generando URL pública para video original: {object_name}")
            url = await video_repository.get_public_url(object_name)
            response.original_url = url
        except Exception as e:
            logger.error(f"Error al generar URL pública para video original {video.original_path}: {str(e)}", exc_info=True)
            response.original_url = None
    
    # Generar URL pública para el video procesado
    if video.processed_path:
        try:
            # Extraer el nombre del objeto del path
            object_name = video.processed_path.split("/", 1)[1] if "/" in video.processed_path else video.processed_path
            url = await video_repository.get_public_url(object_name)
            response.processed_url = url
        except Exception as e:
            logger.warning(f"Error al generar URL pública para video procesado: {str(e)}")
            response.processed_url = None
    
    return response


@api_router.post("/upload", response_model=VideoResponse)
async def upload_video(
    file: UploadFile = File(...),
    video_repository: IVideoRepository = Depends(get_video_repository),
    video_processor = Depends(get_video_processor)
):
    """Endpoint para subir un video"""
    try:
        # Guardar archivo temporalmente
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_path = tmp_file.name
        
        try:
            # Ejecutar caso de uso
            upload_use_case = UploadVideoUseCase(video_repository, video_processor)
            video = await upload_use_case.execute(tmp_path, file.filename)
            
            # Convertir a VideoResponse con URLs públicas
            return await _get_video_response(video, video_repository)
        finally:
            # Limpiar archivo temporal
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
                
    except Exception as e:
        logger.error(
            f"Error 500 al subir video: {type(e).__name__}",
            extra={
                "endpoint": "/upload",
                "file_name": file.filename if file else None,
                "exception_type": type(e).__name__,
                "exception_message": str(e),
                "traceback": traceback.format_exc()
            },
            exc_info=True
        )
        raise HTTPException(status_code=500, detail=str(e))


@api_router.post("/edit", response_model=EditResult)
async def edit_video(
    request: EditRequest,
    video_repository=Depends(get_video_repository),
    edit_repository=Depends(get_edit_repository),
    video_editor_factory=Depends(get_video_editor_factory),
    llm_provider=Depends(get_llm_provider)
):
    """Endpoint para editar un video"""
    logger.info(f"[API] Recibida petición de edición. video_id: {request.video_id}, prompt: {request.user_prompt[:50]}...")
    try:
        logger.debug("[API] Creando EditVideoUseCase...")
        edit_use_case = EditVideoUseCase(
            video_repository,
            edit_repository,
            video_editor_factory,
            llm_provider
        )
        
        logger.info("[API] Ejecutando caso de uso de edición...")
        result = await edit_use_case.execute(request.video_id, request.user_prompt)
        logger.info(f"[API] Edición completada exitosamente. Result ID: {result.id if result else 'N/A'}")
        return result
        
    except VideoNotFoundException as e:
        logger.warning(
            f"Video no encontrado: {request.video_id}",
            extra={
                "endpoint": "/edit",
                "video_id": request.video_id
            }
        )
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(
            f"Error 500 al editar video: {type(e).__name__}",
            extra={
                "endpoint": "/edit",
                "video_id": request.video_id,
                "user_prompt": request.user_prompt,
                "exception_type": type(e).__name__,
                "exception_message": str(e),
                "traceback": traceback.format_exc()
            },
            exc_info=True
        )
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/video/{video_id}", response_model=VideoResponse)
async def get_video(
    video_id: str,
    video_repository: IVideoRepository = Depends(get_video_repository)
):
    """Endpoint para obtener un video por ID"""
    video = await video_repository.get_by_id(video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video no encontrado")
    return await _get_video_response(video, video_repository)


@api_router.get("/video/{video_id}/status")
async def get_video_status(
    video_id: str,
    video_repository: IVideoRepository = Depends(get_video_repository),
    edit_repository: IEditRepository = Depends(get_edit_repository)
):
    """Endpoint para obtener el estado de un video y sus ediciones"""
    video = await video_repository.get_by_id(video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video no encontrado")
    
    edits = await edit_repository.get_by_video_id(video_id)
    
    # Convertir video a VideoResponse con URLs públicas
    video_response = await _get_video_response(video, video_repository)
    
    return {
        "video": video_response,
        "edits": edits,
        "status": str(video.status)
    }


@api_router.get("/videos", response_model=List[VideoResponse])
async def get_all_videos(
    video_repository: IVideoRepository = Depends(get_video_repository)
):
    """Endpoint para obtener todos los videos"""
    videos = await video_repository.get_all()
    # Generar URLs públicas para todos los videos
    video_responses = []
    for video in videos:
        video_response = await _get_video_response(video, video_repository)
        video_responses.append(video_response)
    return video_responses


class RestoreRequest(BaseModel):
    video_id: str
    edit_type: Optional[str] = None  # Tipo de edición a restaurar (opcional)
    restore_all: bool = False  # Si es True, restaura todos los cambios


@api_router.post("/restore", response_model=EditResult)
async def restore_edit(
    request: RestoreRequest,
    video_repository: IVideoRepository = Depends(get_video_repository),
    edit_repository: IEditRepository = Depends(get_edit_repository)
):
    """Endpoint para restaurar cambios en un video"""
    logger.info(f"[API] Recibida petición de restauración. video_id: {request.video_id}, edit_type: {request.edit_type}, restore_all: {request.restore_all}")
    try:
        restore_use_case = RestoreEditUseCase(video_repository, edit_repository)
        
        # Convertir edit_type string a EditType enum si se proporciona
        edit_type_enum = None
        if request.edit_type:
            try:
                edit_type_enum = EditType(request.edit_type)
            except ValueError:
                raise HTTPException(status_code=400, detail=f"Tipo de edición inválido: {request.edit_type}")
        
        result = await restore_use_case.execute(
            video_id=request.video_id,
            edit_type=edit_type_enum,
            restore_all=request.restore_all
        )
        
        logger.info(f"[API] Restauración completada exitosamente. Result ID: {result.id if result else 'N/A'}")
        return result
        
    except VideoNotFoundException as e:
        logger.warning(f"Video no encontrado: {request.video_id}")
        raise HTTPException(status_code=404, detail=str(e))
    except VideoEditorException as e:
        logger.error(f"Error al restaurar cambios: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(
            f"Error 500 al restaurar cambios: {type(e).__name__}",
            extra={
                "endpoint": "/restore",
                "video_id": request.video_id,
                "edit_type": request.edit_type,
                "restore_all": request.restore_all,
                "exception_type": type(e).__name__,
                "exception_message": str(e),
                "traceback": traceback.format_exc()
            },
            exc_info=True
        )
        raise HTTPException(status_code=500, detail=str(e))


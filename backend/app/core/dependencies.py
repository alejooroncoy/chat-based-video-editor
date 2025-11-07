"""Dependencias para inyección en FastAPI"""
from functools import lru_cache
from app.core.config import settings
from app.domain.interfaces.video_repository import IVideoRepository
from app.domain.interfaces.edit_repository import IEditRepository
from app.domain.interfaces.llm_provider import ILLMProvider
from app.domain.interfaces.video_processor import IVideoProcessor
from app.application.factories.storage_factory import StorageFactory
from app.application.factories.llm_provider_factory import LLMProviderFactory
from app.application.factories.video_editor_factory import VideoEditorFactory


@lru_cache()
def get_video_repository() -> IVideoRepository:
    """Obtiene el repositorio de videos"""
    return StorageFactory.create_repository()


@lru_cache()
def get_edit_repository() -> IEditRepository:
    """Obtiene el repositorio de ediciones"""
    from app.infrastructure.repositories.file_edit_repository import FileEditRepository
    return FileEditRepository()


@lru_cache()
def get_llm_provider() -> ILLMProvider:
    """Obtiene el proveedor de LLM"""
    return LLMProviderFactory.create_provider()


@lru_cache()
def get_video_processor() -> IVideoProcessor:
    """Obtiene el procesador de video"""
    from app.infrastructure.video.ffmpeg_processor import FFmpegVideoProcessor
    return FFmpegVideoProcessor()


@lru_cache()
def get_video_editor_factory() -> VideoEditorFactory:
    """Obtiene el factory de editores de video"""
    video_processor = get_video_processor()
    return VideoEditorFactory(video_processor)


"""Excepciones personalizadas de la aplicación"""


class VideoEditorException(Exception):
    """Excepción base para el editor de video"""
    pass


class VideoNotFoundException(VideoEditorException):
    """Excepción cuando no se encuentra un video"""
    pass


class EditCommandException(VideoEditorException):
    """Excepción relacionada con comandos de edición"""
    pass


class StorageException(VideoEditorException):
    """Excepción relacionada con almacenamiento"""
    pass


class LLMException(VideoEditorException):
    """Excepción relacionada con LLM"""
    pass


class VideoProcessingException(VideoEditorException):
    """Excepción relacionada con procesamiento de video"""
    pass


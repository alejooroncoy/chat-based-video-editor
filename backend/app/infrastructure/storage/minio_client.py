from minio import Minio
from minio.error import S3Error
from app.core.config import settings
from app.core.exceptions import StorageException
import os
import logging

logger = logging.getLogger(__name__)


class MinIOClient:
    """Cliente para interactuar con MinIO"""
    
    def __init__(self):
        # Validar que las credenciales estén configuradas
        if not settings.MINIO_ACCESS_KEY or not settings.MINIO_SECRET_KEY:
            raise StorageException(
                "Las credenciales de MinIO no están configuradas. "
                "Verifica las variables de entorno MINIO_ACCESS_KEY y MINIO_SECRET_KEY"
            )
        
        logger.info(f"Conectando a MinIO en {settings.MINIO_ENDPOINT}")
        logger.debug(f"Bucket: {settings.MINIO_BUCKET_NAME}, Secure: {settings.MINIO_SECURE}")
        
        try:
            self._client = Minio(
                settings.MINIO_ENDPOINT,
                access_key=settings.MINIO_ACCESS_KEY,
                secret_key=settings.MINIO_SECRET_KEY,
                secure=settings.MINIO_SECURE
            )
            self._bucket_name = settings.MINIO_BUCKET_NAME
            self._ensure_bucket_exists()
        except Exception as e:
            error_msg = (
                f"Error al inicializar cliente MinIO: {str(e)}\n"
                f"Endpoint: {settings.MINIO_ENDPOINT}\n"
                f"Access Key: {settings.MINIO_ACCESS_KEY[:3]}*** (primeros 3 caracteres)\n"
                f"Verifica que las credenciales sean correctas y que MinIO esté ejecutándose."
            )
            logger.error(error_msg)
            raise StorageException(error_msg)
    
    def _ensure_bucket_exists(self):
        """Asegura que el bucket existe"""
        try:
            if not self._client.bucket_exists(self._bucket_name):
                logger.info(f"El bucket '{self._bucket_name}' no existe. Creándolo...")
                self._client.make_bucket(self._bucket_name)
                logger.info(f"Bucket '{self._bucket_name}' creado exitosamente")
            else:
                logger.info(f"El bucket '{self._bucket_name}' ya existe")
        except S3Error as e:
            error_code = e.code if hasattr(e, 'code') else 'Unknown'
            error_msg = (
                f"Error de MinIO al verificar/crear bucket '{self._bucket_name}':\n"
                f"Código: {error_code}\n"
                f"Mensaje: {str(e)}\n"
            )
            
            if error_code == 'SignatureDoesNotMatch':
                error_msg += (
                    "\nLas credenciales de MinIO no coinciden.\n"
                    "Verifica que MINIO_ACCESS_KEY y MINIO_SECRET_KEY sean correctas.\n"
                    "Si estás usando Docker, verifica que MINIO_ROOT_USER y MINIO_ROOT_PASSWORD coincidan."
                )
            elif error_code == 'AccessDenied':
                error_msg += (
                    "\nAcceso denegado. Verifica que las credenciales tengan permisos suficientes."
                )
            elif error_code == 'NoSuchBucket':
                error_msg += (
                    "\nEl bucket no existe y no se pudo crear. Verifica permisos."
                )
            
            logger.error(error_msg)
            raise StorageException(error_msg)
    
    def upload_file(self, file_path: str, object_name: str) -> str:
        """Sube un archivo a MinIO"""
        try:
            if not os.path.exists(file_path):
                raise StorageException(f"El archivo no existe: {file_path}")
            
            file_size = os.path.getsize(file_path)
            logger.info(f"Subiendo archivo a MinIO: {object_name} (tamaño: {file_size} bytes)")
            
            self._client.fput_object(
                bucket_name=self._bucket_name,
                object_name=object_name,
                file_path=file_path
            )
            
            # Verificar que el archivo se subió correctamente
            if self.file_exists(object_name):
                logger.info(f"Archivo subido exitosamente a MinIO: {object_name}")
            else:
                logger.error(f"Archivo no encontrado en MinIO después de subir: {object_name}")
                raise StorageException(f"El archivo no se subió correctamente a MinIO: {object_name}")
            
            return f"{self._bucket_name}/{object_name}"
        except S3Error as e:
            logger.error(f"Error S3 al subir archivo {object_name}: {str(e)}")
            raise StorageException(f"Error al subir archivo: {str(e)}")
    
    def download_file(self, object_name: str, destination_path: str) -> str:
        """Descarga un archivo de MinIO"""
        try:
            os.makedirs(os.path.dirname(destination_path), exist_ok=True)
            
            self._client.fget_object(
                bucket_name=self._bucket_name,
                object_name=object_name,
                file_path=destination_path
            )
            
            return destination_path
        except S3Error as e:
            raise StorageException(f"Error al descargar archivo: {str(e)}")
    
    def delete_file(self, object_name: str) -> bool:
        """Elimina un archivo de MinIO"""
        try:
            self._client.remove_object(
                bucket_name=self._bucket_name,
                object_name=object_name
            )
            return True
        except S3Error as e:
            raise StorageException(f"Error al eliminar archivo: {str(e)}")
    
    def file_exists(self, object_name: str) -> bool:
        """Verifica si un archivo existe en MinIO"""
        try:
            logger.debug(f"Verificando existencia - bucket: {self._bucket_name}, object_name: {object_name}")
            self._client.stat_object(
                bucket_name=self._bucket_name,
                object_name=object_name
            )
            logger.debug(f"Archivo existe: {object_name}")
            return True
        except S3Error as e:
            if hasattr(e, 'code') and e.code == 'NoSuchKey':
                logger.debug(f"Archivo no encontrado (NoSuchKey) - bucket: {self._bucket_name}, object_name: {object_name}")
                return False
            logger.warning(f"Error al verificar existencia de archivo {object_name} (bucket: {self._bucket_name}): {str(e)}")
            return False
        except Exception as e:
            logger.warning(f"Error inesperado al verificar archivo {object_name} (bucket: {self._bucket_name}): {str(e)}")
            return False
    
    def get_file_url(self, object_name: str, expires_in_seconds: int = 3600) -> str:
        """Obtiene una URL temporal para un archivo"""
        try:
            from datetime import timedelta
            logger.debug(f"Generando URL para object_name: {object_name} (bucket: {self._bucket_name})")
            # Verificar que el archivo existe antes de generar la URL
            if not self.file_exists(object_name):
                logger.error(f"Archivo no existe en MinIO - bucket: {self._bucket_name}, object_name: {object_name}")
                raise StorageException(f"El archivo no existe en MinIO: {object_name}")
            
            url = self._client.presigned_get_object(
                bucket_name=self._bucket_name,
                object_name=object_name,
                expires=timedelta(seconds=expires_in_seconds)
            )
            logger.debug(f"URL presignada generada para: {object_name} (primeros 100 chars: {url[:100]}...)")
            return url
        except S3Error as e:
            logger.error(f"Error S3 al generar URL para {object_name}: {str(e)}")
            raise StorageException(f"Error al generar URL: {str(e)}")


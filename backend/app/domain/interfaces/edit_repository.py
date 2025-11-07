from abc import ABC, abstractmethod
from typing import Optional, List
from app.domain.entities.edit_result import EditResult


class IEditRepository(ABC):
    """Interfaz para repositorio de ediciones"""
    
    @abstractmethod
    async def save(self, edit_result: EditResult) -> EditResult:
        """Guarda un resultado de edición"""
        pass
    
    @abstractmethod
    async def get_by_id(self, edit_id: str) -> Optional[EditResult]:
        """Obtiene un resultado de edición por ID"""
        pass
    
    @abstractmethod
    async def get_by_video_id(self, video_id: str) -> List[EditResult]:
        """Obtiene todos los resultados de edición de un video"""
        pass
    
    @abstractmethod
    async def get_all(self) -> List[EditResult]:
        """Obtiene todos los resultados de edición"""
        pass
    
    @abstractmethod
    async def update(self, edit_result: EditResult) -> EditResult:
        """Actualiza un resultado de edición"""
        pass


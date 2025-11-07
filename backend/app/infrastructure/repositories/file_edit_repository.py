from typing import Optional, List
from app.domain.entities.edit_result import EditResult
from app.domain.interfaces.edit_repository import IEditRepository
import json
import os
from datetime import datetime


class FileEditRepository(IEditRepository):
    """Implementación del repositorio de ediciones usando archivos"""
    
    def __init__(self, storage_path: str = "/tmp/edits"):
        self._storage_path = storage_path
        os.makedirs(storage_path, exist_ok=True)
        self._edits: dict = {}  # En memoria por ahora
    
    async def save(self, edit_result: EditResult) -> EditResult:
        """Guarda un resultado de edición"""
        self._edits[edit_result.id] = edit_result
        
        # Guardar también en archivo
        file_path = os.path.join(self._storage_path, f"{edit_result.id}.json")
        with open(file_path, "w") as f:
            json.dump(edit_result.model_dump(), f, default=str)
        
        return edit_result
    
    async def get_by_id(self, edit_id: str) -> Optional[EditResult]:
        """Obtiene un resultado de edición por ID"""
        return self._edits.get(edit_id)
    
    async def get_by_video_id(self, video_id: str) -> List[EditResult]:
        """Obtiene todos los resultados de edición de un video"""
        return [edit for edit in self._edits.values() if edit.video_id == video_id]
    
    async def get_all(self) -> List[EditResult]:
        """Obtiene todos los resultados de edición"""
        return list(self._edits.values())
    
    async def update(self, edit_result: EditResult) -> EditResult:
        """Actualiza un resultado de edición"""
        if edit_result.id not in self._edits:
            return await self.save(edit_result)
        
        self._edits[edit_result.id] = edit_result
        
        # Actualizar archivo
        file_path = os.path.join(self._storage_path, f"{edit_result.id}.json")
        with open(file_path, "w") as f:
            json.dump(edit_result.model_dump(), f, default=str)
        
        return edit_result


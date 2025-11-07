from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from app.domain.entities.edit_command import EditCommand


class IEditHandler(ABC):
    """Interfaz base para handlers de edición"""
    
    def __init__(self):
        self._next_handler: Optional['IEditHandler'] = None
    
    def set_next(self, handler: 'IEditHandler') -> 'IEditHandler':
        """Establece el siguiente handler en la cadena"""
        self._next_handler = handler
        return handler
    
    @abstractmethod
    async def handle(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Procesa el contexto y pasa al siguiente handler si existe.
        Retorna el contexto actualizado.
        """
        if self._next_handler:
            return await self._next_handler.handle(context)
        return context


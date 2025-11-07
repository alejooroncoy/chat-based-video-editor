from abc import ABC, abstractmethod
from app.domain.entities.edit_command import EditCommand
from app.domain.entities.edit_result import EditResult


class IEditStrategy(ABC):
    """Interfaz base para estrategias de edición"""
    
    @abstractmethod
    async def execute(self, command: EditCommand, video_path: str, output_path: str) -> EditResult:
        """Ejecuta la edición según la estrategia"""
        pass
    
    @abstractmethod
    def can_handle(self, edit_type: str) -> bool:
        """Verifica si la estrategia puede manejar el tipo de edición"""
        pass


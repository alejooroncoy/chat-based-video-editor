from abc import ABC, abstractmethod
from typing import Dict, Any
from app.domain.entities.edit_command import EditCommand


class ILLMProvider(ABC):
    """Interfaz para proveedores de LLM"""
    
    @abstractmethod
    async def parse_command(self, user_prompt: str, video_context: Dict[str, Any]) -> EditCommand:
        """Parsea un comando del usuario y retorna un EditCommand"""
        pass
    
    @abstractmethod
    async def generate_response(self, prompt: str) -> str:
        """Genera una respuesta del LLM"""
        pass


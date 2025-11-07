from typing import Dict, Any
from app.domain.entities.edit_command import EditCommand
from app.domain.interfaces.llm_provider import ILLMProvider
from app.core.exceptions import LLMException


class ParseCommandUseCase:
    """Caso de uso para parsear un comando del usuario"""
    
    def __init__(self, llm_provider: ILLMProvider):
        self._llm_provider = llm_provider
    
    async def execute(self, user_prompt: str, video_context: Dict[str, Any]) -> EditCommand:
        """Ejecuta el caso de uso de parsear comando"""
        try:
            edit_command = await self._llm_provider.parse_command(
                user_prompt=user_prompt,
                video_context=video_context
            )
            return edit_command
        except Exception as e:
            raise LLMException(f"Error al parsear comando: {str(e)}")


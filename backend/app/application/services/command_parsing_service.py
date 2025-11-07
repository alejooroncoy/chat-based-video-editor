from typing import Dict, Any
from app.domain.entities.edit_command import EditCommand
from app.application.use_cases.parse_command_use_case import ParseCommandUseCase
from app.core.exceptions import LLMException


class CommandParsingService:
    """Servicio para parsear comandos"""
    
    def __init__(self, parse_command_use_case: ParseCommandUseCase):
        self._parse_command_use_case = parse_command_use_case
    
    async def parse_command(self, user_prompt: str, video_context: Dict[str, Any]) -> EditCommand:
        """Parsea un comando del usuario"""
        try:
            return await self._parse_command_use_case.execute(user_prompt, video_context)
        except Exception as e:
            raise LLMException(f"Error en servicio de parsing: {str(e)}")


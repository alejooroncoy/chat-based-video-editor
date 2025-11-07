from typing import Dict, Any
import logging
from app.domain.entities.edit_command import EditCommand
from app.domain.interfaces.llm_provider import ILLMProvider
from app.application.handlers.edit_handler import IEditHandler

logger = logging.getLogger(__name__)


class ParseCommandHandler(IEditHandler):
    """Handler para parsear comandos del usuario usando LLM"""
    
    def __init__(self, llm_provider: ILLMProvider):
        super().__init__()
        self._llm_provider = llm_provider
        logger.debug("ParseCommandHandler inicializado")
    
    async def handle(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Parsea el comando del usuario y crea un EditCommand"""
        logger.info("[ParseHandler] Iniciando parseo de comando")
        user_prompt = context.get("user_prompt")
        video_id = context.get("video_id")
        
        logger.debug(f"[ParseHandler] video_id: {video_id}, user_prompt: {user_prompt[:50] if user_prompt else 'None'}...")
        
        if not user_prompt or not video_id:
            error_msg = "Faltan parámetros requeridos: user_prompt o video_id"
            logger.error(f"[ParseHandler] {error_msg}")
            context["error"] = error_msg
            return await super().handle(context)
        
        try:
            # Incluir información sobre ediciones previas y subtítulos existentes
            existing_subtitles = context.get("existing_subtitles", [])
            previous_edits = context.get("previous_edits", [])
            
            video_context = {
                "video_id": video_id,
                "video_info": context.get("video_info", {}),
                "existing_subtitles": [
                    {
                        "text": sub.text,
                        "start_time": sub.start_time,
                        "end_time": sub.end_time,
                        "font_size": sub.font_size,
                        "font_style": sub.font_style,
                        "font_color": sub.font_color
                    }
                    for sub in existing_subtitles
                ] if existing_subtitles else [],
                "has_previous_edits": len(previous_edits) > 0
            }
            
            logger.info(f"[ParseHandler] Llamando a LLM provider para parsear comando (video_id: {video_id}, subtítulos existentes: {len(existing_subtitles)})")
            edit_command = await self._llm_provider.parse_command(
                user_prompt=user_prompt,
                video_context=video_context
            )
            
            logger.info(f"[ParseHandler] Comando parseado exitosamente: edit_type={edit_command.edit_type}")
            context["edit_command"] = edit_command
            context["parsed"] = True
        except Exception as e:
            error_msg = f"Error al parsear comando: {str(e)}"
            logger.error(f"[ParseHandler] {error_msg}", exc_info=True)
            context["error"] = error_msg
            context["parsed"] = False
        
        logger.info(f"[ParseHandler] Finalizando. parsed={context.get('parsed', False)}, error={context.get('error', 'None')}")
        return await super().handle(context)


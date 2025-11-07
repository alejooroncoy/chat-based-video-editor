from typing import Dict, Any
import json
import logging
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, SystemMessage
from langchain.memory.buffer import ConversationBufferMemory
from app.domain.entities.edit_command import EditCommand, EditType
from app.domain.entities.subtitle_config import SubtitleConfig
from app.domain.interfaces.llm_provider import ILLMProvider
from app.core.config import settings
from app.core.exceptions import LLMException
from app.infrastructure.llm.prompt_builder import PromptBuilder

logger = logging.getLogger(__name__)


class GeminiLLMProvider(ILLMProvider):
    """Proveedor de LLM usando Gemini a través de LangChain"""
    
    def __init__(self):
        if not settings.GEMINI_API_KEY:
            raise LLMException("GEMINI_API_KEY no está configurada")
        
        # Lista de modelos a probar en orden de preferencia
        # Nota: La disponibilidad puede variar según la región y la API key
        self._models_to_try = [
            "gemini-2.5-flash",  # Modelo rápido
            "gemini-2.5-pro",  # Modelo más avanzado
        ]
        
        # Inicializar con el primer modelo (se cambiará si falla)
        self._current_model_index = 0
        self._llm = ChatGoogleGenerativeAI(
            model=self._models_to_try[self._current_model_index],
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0.3,
            convert_system_message_to_human=True,
            max_retries=0  # Deshabilitar reintentos para fallar rápido y probar otros modelos
        )
        self._prompt_builder = PromptBuilder()
        
        # Diccionario para mantener memoria de conversación por video_id
        # Cada video tiene su propia memoria de conversación
        self._memories: Dict[str, ConversationBufferMemory] = {}
        
        logger.info(f"GeminiLLMProvider inicializado con modelo: {self._models_to_try[self._current_model_index]}")
    
    def _try_next_model(self, messages):
        """Intenta con el siguiente modelo disponible"""
        for i in range(self._current_model_index + 1, len(self._models_to_try)):
            try:
                logger.warning(f"[LLM] Intentando con modelo alternativo: {self._models_to_try[i]}")
                llm = ChatGoogleGenerativeAI(
                    model=self._models_to_try[i],
                    google_api_key=settings.GEMINI_API_KEY,
                    temperature=0.3,
                    convert_system_message_to_human=True,
                    max_retries=0  # Deshabilitar reintentos para fallar rápido
                )
                response = llm.invoke(messages)
                # Si funciona, actualizar el modelo actual
                self._llm = llm
                self._current_model_index = i
                logger.info(f"[LLM] Modelo cambiado exitosamente a: {self._models_to_try[i]}")
                return response
            except Exception as e:
                error_str = str(e)
                logger.warning(f"[LLM] Modelo {self._models_to_try[i]} tampoco disponible: {error_str[:200]}")
                continue
        return None
    
    def _get_or_create_memory(self, video_id: str) -> ConversationBufferMemory:
        """Obtiene o crea una memoria de conversación para un video_id específico"""
        if video_id not in self._memories:
            self._memories[video_id] = ConversationBufferMemory(
                return_messages=True,
                memory_key="chat_history"
            )
            logger.debug(f"[LLM] Memoria creada para video_id: {video_id}")
        return self._memories[video_id]
    
    def clear_memory(self, video_id: str) -> None:
        """Limpia la memoria de conversación para un video_id específico"""
        if video_id in self._memories:
            del self._memories[video_id]
            logger.info(f"[LLM] Memoria limpiada para video_id: {video_id}")
    
    async def parse_command(self, user_prompt: str, video_context: Dict[str, Any]) -> EditCommand:
        """Entiende la intención del usuario de manera conversacional y genera un EditCommand"""
        video_id = video_context.get("video_id", "N/A")
        logger.info(f"[LLM] Iniciando parse_command para video_id: {video_id}")
        logger.debug(f"[LLM] User prompt: {user_prompt[:100]}...")
        logger.debug(f"[LLM] Video context: {video_context}")
        
        try:
            # Obtener o crear memoria de conversación para este video
            memory = self._get_or_create_memory(video_id)
            
            logger.debug("[LLM] Construyendo prompt conversacional...")
            # Construir prompt conversacional
            prompt = self._prompt_builder.build_parse_command_prompt(user_prompt, video_context)
            logger.debug(f"[LLM] Prompt construido (longitud: {len(prompt)} caracteres)")
            
            # Obtener historial de conversación de la memoria
            chat_history = memory.buffer_as_messages if memory.return_messages else []
            logger.debug(f"[LLM] Historial de conversación: {len(chat_history)} mensajes previos")
            
            # Construir lista de mensajes con historial
            messages = [SystemMessage(content=PromptBuilder.SYSTEM_PROMPT)]
            
            # Agregar historial de conversación (excluyendo SystemMessage si existe)
            for msg in chat_history:
                if not isinstance(msg, SystemMessage):
                    messages.append(msg)
            
            # Agregar el nuevo mensaje del usuario
            messages.append(HumanMessage(content=prompt))
            
            logger.info(f"[LLM] Invocando modelo Gemini con {len(messages)} mensajes (incluyendo historial)...")
            try:
                response = self._llm.invoke(messages)
                logger.info("[LLM] Respuesta recibida de Gemini")
            except Exception as e:
                error_str = str(e)
                error_type = type(e).__name__
                logger.error(f"[LLM] Error al invocar modelo: {error_type} - {error_str}", exc_info=True)
                
                if "404" in error_str or "not found" in error_str.lower() or "not supported" in error_str.lower():
                    logger.warning(f"[LLM] Modelo '{self._models_to_try[self._current_model_index]}' no disponible (404/NotFound), intentando con modelos alternativos...")
                    response = self._try_next_model(messages)
                    if response is None:
                        error_msg = f"Ninguno de los modelos de Gemini está disponible. Modelos probados: {self._models_to_try}. Verifica tu API key y la disponibilidad de los modelos en tu región. Error original: {error_str}"
                        logger.error(f"[LLM] {error_msg}")
                        raise LLMException(error_msg)
                    logger.info("[LLM] Respuesta recibida de Gemini (modelo alternativo)")
                else:
                    logger.error("[LLM] Error no relacionado con disponibilidad del modelo, re-lanzando excepción")
                    raise
            
            response_text = response.content.strip()
            logger.debug(f"[LLM] Respuesta raw (primeros 200 chars): {response_text[:200]}...")
            
            # Guardar mensajes en la memoria de conversación
            # Guardamos el user_prompt original, no el prompt completo con contexto
            memory.chat_memory.add_user_message(user_prompt)
            memory.chat_memory.add_ai_message(response_text)
            logger.debug(f"[LLM] Mensajes guardados en memoria. Total mensajes: {len(memory.chat_memory.messages)}")
            
            # Limpiar la respuesta si tiene markdown
            if "```json" in response_text:
                logger.debug("[LLM] Limpiando respuesta con formato ```json")
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                logger.debug("[LLM] Limpiando respuesta con formato ```")
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            logger.debug(f"[LLM] Respuesta limpiada (longitud: {len(response_text)} caracteres)")
            
            # Parsear JSON
            logger.debug("[LLM] Parseando JSON...")
            command_data = json.loads(response_text)
            logger.info(f"[LLM] JSON parseado correctamente. Edit type: {command_data.get('edit_type', 'N/A')}")
            
            # Construir EditCommand basado en la intención entendida
            edit_type = EditType(command_data.get("edit_type", "add_subtitles"))
            
            subtitles = None
            if "subtitles" in command_data and command_data["subtitles"]:
                subtitles = [
                    SubtitleConfig(**subtitle) for subtitle in command_data["subtitles"]
                ]
                logger.info(f"[LLM] {len(subtitles)} subtítulos encontrados")
            
            edit_command = EditCommand(
                video_id=video_context.get("video_id", ""),
                edit_type=edit_type,
                subtitles=subtitles,
                font_style=command_data.get("font_style"),
                font_size=command_data.get("font_size"),
                font_color=command_data.get("font_color"),
                volume=command_data.get("volume"),
                volume_start_time=command_data.get("volume_start_time"),
                volume_end_time=command_data.get("volume_end_time"),
                saturation=command_data.get("saturation"),
                saturation_start_time=command_data.get("saturation_start_time"),
                saturation_end_time=command_data.get("saturation_end_time"),
                brightness=command_data.get("brightness"),
                brightness_start_time=command_data.get("brightness_start_time"),
                brightness_end_time=command_data.get("brightness_end_time"),
                contrast=command_data.get("contrast"),
                contrast_start_time=command_data.get("contrast_start_time"),
                contrast_end_time=command_data.get("contrast_end_time"),
                user_prompt=user_prompt,
                info_message=command_data.get("info_message")
            )
            
            logger.info(f"[LLM] EditCommand creado exitosamente: edit_type={edit_type}, subtitles_count={len(subtitles) if subtitles else 0}")
            return edit_command
            
        except json.JSONDecodeError as e:
            error_msg = f"Error al parsear respuesta JSON del LLM. Respuesta recibida: {response_text[:200] if 'response_text' in locals() else 'N/A'}. Error: {str(e)}"
            logger.error(f"[LLM] {error_msg}", exc_info=True)
            raise LLMException(error_msg)
        except Exception as e:
            error_msg = f"Error al procesar la solicitud del usuario: {str(e)}"
            logger.error(f"[LLM] {error_msg}", exc_info=True)
            raise LLMException(error_msg)
    
    async def generate_response(self, prompt: str) -> str:
        """Genera una respuesta del LLM"""
        try:
            messages = [HumanMessage(content=prompt)]
            response = self._llm.invoke(messages)
            return response.content.strip()
        except Exception as e:
            raise LLMException(f"Error al generar respuesta: {str(e)}")


from typing import Dict, Any
from app.domain.entities.edit_command import EditCommand, EditType
from app.application.handlers.edit_handler import IEditHandler


class ValidateCommandHandler(IEditHandler):
    """Handler para validar comandos de edición"""
    
    async def handle(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Valida el comando de edición"""
        if context.get("error") or not context.get("parsed"):
            return await super().handle(context)
        
        edit_command: EditCommand = context.get("edit_command")
        
        if not edit_command:
            context["error"] = "No hay comando de edición para validar"
            context["validated"] = False
            return await super().handle(context)
        
        try:
            # Validar que el tipo de edición sea válido
            if not any(edit_command.edit_type == edit_type for edit_type in EditType):
                context["error"] = f"Tipo de edición inválido: {edit_command.edit_type}"
                context["validated"] = False
                return await super().handle(context)
            
            # Verificar primero si hay datos para procesar una edición real
            has_edition_data = False
            
            if edit_command.edit_type in [EditType.ADD_SUBTITLES, EditType.MODIFY_SUBTITLES]:
                has_edition_data = edit_command.subtitles and len(edit_command.subtitles) > 0
            elif edit_command.edit_type == EditType.CHANGE_FONT_STYLE:
                has_edition_data = bool(edit_command.font_style)
                # Si no hay subtítulos pero hay subtítulos existentes, usar los existentes
                existing_subtitles = context.get("existing_subtitles", [])
                if (not edit_command.subtitles or len(edit_command.subtitles) == 0) and existing_subtitles:
                    from app.domain.entities.subtitle_config import SubtitleConfig
                    edit_command.subtitles = [
                        SubtitleConfig(
                            text=sub.text if hasattr(sub, 'text') else (sub.get("text", "") if isinstance(sub, dict) else ""),
                            start_time=sub.start_time if hasattr(sub, 'start_time') else (sub.get("start_time", 0) if isinstance(sub, dict) else 0),
                            end_time=sub.end_time if hasattr(sub, 'end_time') else (sub.get("end_time", 0) if isinstance(sub, dict) else 0),
                            font_size=sub.font_size if hasattr(sub, 'font_size') else (sub.get("font_size", 24) if isinstance(sub, dict) else 24),
                            font_style=edit_command.font_style,  # Aplicar el nuevo estilo
                            font_color=sub.font_color if hasattr(sub, 'font_color') else (sub.get("font_color", "white") if isinstance(sub, dict) else "white")
                        )
                        for sub in existing_subtitles
                    ]
                    has_edition_data = True
            elif edit_command.edit_type == EditType.CHANGE_FONT_SIZE:
                has_edition_data = bool(edit_command.font_size and 10 <= edit_command.font_size <= 100)
                # Si no hay subtítulos pero hay subtítulos existentes, usar los existentes
                existing_subtitles = context.get("existing_subtitles", [])
                if (not edit_command.subtitles or len(edit_command.subtitles) == 0) and existing_subtitles:
                    from app.domain.entities.subtitle_config import SubtitleConfig
                    edit_command.subtitles = [
                        SubtitleConfig(
                            text=sub.text if hasattr(sub, 'text') else (sub.get("text", "") if isinstance(sub, dict) else ""),
                            start_time=sub.start_time if hasattr(sub, 'start_time') else (sub.get("start_time", 0) if isinstance(sub, dict) else 0),
                            end_time=sub.end_time if hasattr(sub, 'end_time') else (sub.get("end_time", 0) if isinstance(sub, dict) else 0),
                            font_size=edit_command.font_size,  # Aplicar el nuevo tamaño
                            font_style=sub.font_style if hasattr(sub, 'font_style') else (sub.get("font_style", "normal") if isinstance(sub, dict) else "normal"),
                            font_color=sub.font_color if hasattr(sub, 'font_color') else (sub.get("font_color", "white") if isinstance(sub, dict) else "white")
                        )
                        for sub in existing_subtitles
                    ]
                    has_edition_data = True
            elif edit_command.edit_type == EditType.CHANGE_FONT_COLOR:
                has_edition_data = bool(edit_command.font_color)
                # Si no hay subtítulos pero hay subtítulos existentes, usar los existentes
                existing_subtitles = context.get("existing_subtitles", [])
                if (not edit_command.subtitles or len(edit_command.subtitles) == 0) and existing_subtitles:
                    # El LLM debería haberlos incluido, pero si no, usar los existentes
                    from app.domain.entities.subtitle_config import SubtitleConfig
                    edit_command.subtitles = [
                        SubtitleConfig(
                            text=sub.text if hasattr(sub, 'text') else (sub.get("text", "") if isinstance(sub, dict) else ""),
                            start_time=sub.start_time if hasattr(sub, 'start_time') else (sub.get("start_time", 0) if isinstance(sub, dict) else 0),
                            end_time=sub.end_time if hasattr(sub, 'end_time') else (sub.get("end_time", 0) if isinstance(sub, dict) else 0),
                            font_size=sub.font_size if hasattr(sub, 'font_size') else (sub.get("font_size", 24) if isinstance(sub, dict) else 24),
                            font_style=sub.font_style if hasattr(sub, 'font_style') else (sub.get("font_style", "normal") if isinstance(sub, dict) else "normal"),
                            font_color=edit_command.font_color  # Aplicar el nuevo color
                        )
                        for sub in existing_subtitles
                    ]
                    has_edition_data = True  # Ahora sí tiene datos
            elif edit_command.edit_type == EditType.CHANGE_VOLUME:
                has_edition_data = edit_command.volume is not None
            elif edit_command.edit_type == EditType.CHANGE_SATURATION:
                has_edition_data = edit_command.saturation is not None
            elif edit_command.edit_type == EditType.CHANGE_BRIGHTNESS:
                has_edition_data = edit_command.brightness is not None
            elif edit_command.edit_type == EditType.CHANGE_CONTRAST:
                has_edition_data = edit_command.contrast is not None
            
            # Si NO hay datos para edición PERO hay info_message, es solo una respuesta informativa
            if not has_edition_data and edit_command.info_message:
                context["validated"] = True
                context["is_info_response"] = True
                context["info_message"] = edit_command.info_message
                return await super().handle(context)
            
            # Si hay datos para edición, validar según el tipo
            if edit_command.edit_type in [EditType.ADD_SUBTITLES, EditType.MODIFY_SUBTITLES]:
                if not edit_command.subtitles or len(edit_command.subtitles) == 0:
                    context["error"] = "Se requieren subtítulos para este tipo de edición"
                    context["validated"] = False
                    return await super().handle(context)
            
            if edit_command.edit_type == EditType.CHANGE_FONT_STYLE:
                if not edit_command.font_style:
                    context["error"] = "Se requiere font_style para cambiar el estilo"
                    context["validated"] = False
                    return await super().handle(context)
            
            if edit_command.edit_type == EditType.CHANGE_FONT_SIZE:
                if not edit_command.font_size or edit_command.font_size < 10 or edit_command.font_size > 100:
                    context["error"] = "Se requiere font_size válido (10-100)"
                    context["validated"] = False
                    return await super().handle(context)
            
            if edit_command.edit_type == EditType.CHANGE_FONT_COLOR:
                if not edit_command.font_color:
                    context["error"] = "Se requiere font_color para cambiar el color"
                    context["validated"] = False
                    return await super().handle(context)
            
            if edit_command.edit_type == EditType.CHANGE_VOLUME:
                if edit_command.volume is None:
                    context["error"] = "Se requiere volume para cambiar el volumen"
                    context["validated"] = False
                    return await super().handle(context)
            
            if edit_command.edit_type == EditType.CHANGE_SATURATION:
                if edit_command.saturation is None:
                    context["error"] = "Se requiere saturation para cambiar la saturación"
                    context["validated"] = False
                    return await super().handle(context)
            
            if edit_command.edit_type == EditType.CHANGE_BRIGHTNESS:
                if edit_command.brightness is None:
                    context["error"] = "Se requiere brightness para cambiar el brillo"
                    context["validated"] = False
                    return await super().handle(context)
            
            if edit_command.edit_type == EditType.CHANGE_CONTRAST:
                if edit_command.contrast is None:
                    context["error"] = "Se requiere contrast para cambiar el contraste"
                    context["validated"] = False
                    return await super().handle(context)
            
            # Si llegamos aquí, hay una edición real que hacer (aunque tenga info_message)
            context["validated"] = True
        except Exception as e:
            context["error"] = f"Error al validar comando: {str(e)}"
            context["validated"] = False
        
        return await super().handle(context)


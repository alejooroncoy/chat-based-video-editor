from typing import Dict, Any
from app.domain.entities.edit_command import EditCommand
from app.application.factories.video_editor_factory import VideoEditorFactory
from app.application.handlers.edit_handler import IEditHandler
import os
import uuid


class ExecuteEditHandler(IEditHandler):
    """Handler para ejecutar la edición del video"""
    
    def __init__(self, video_editor_factory: VideoEditorFactory):
        super().__init__()
        self._video_editor_factory = video_editor_factory
    
    async def handle(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Ejecuta la edición del video"""
        if context.get("error") or not context.get("validated"):
            return await super().handle(context)
        
        # Si es una respuesta informativa, no ejecutar edición
        if context.get("is_info_response"):
            context["executed"] = True
            context["is_info"] = True
            return await super().handle(context)
        
        edit_command: EditCommand = context.get("edit_command")
        video_path = context.get("video_path")
        
        if not video_path:
            context["error"] = "No hay ruta de video para procesar"
            context["executed"] = False
            return await super().handle(context)
        
        try:
            # Generar ruta de salida
            output_dir = context.get("output_dir", "/tmp")
            output_filename = f"edited_{uuid.uuid4()}.mp4"
            output_path = os.path.join(output_dir, output_filename)
            
            # Obtener estrategia apropiada
            strategy = self._video_editor_factory.get_strategy(edit_command.edit_type)
            
            # Ejecutar edición
            edit_result = await strategy.execute(
                command=edit_command,
                video_path=video_path,
                output_path=output_path
            )
            
            context["edit_result"] = edit_result
            context["output_path"] = output_path
            context["executed"] = True
        except Exception as e:
            context["error"] = f"Error al ejecutar edición: {str(e)}"
            context["executed"] = False
        
        return await super().handle(context)


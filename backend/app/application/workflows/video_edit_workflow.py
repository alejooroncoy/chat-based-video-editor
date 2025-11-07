from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from app.domain.entities.edit_command import EditCommand
from app.domain.entities.edit_result import EditResult


class WorkflowState(TypedDict):
    """Estado del workflow"""
    video_id: str
    user_prompt: str
    edit_command: EditCommand | None
    edit_result: EditResult | None
    error: str | None
    step: str


class VideoEditWorkflow:
    """Workflow de LangGraph para editar videos"""
    
    def __init__(self, edit_use_case):
        self._edit_use_case = edit_use_case
        self._graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Construye el grafo del workflow"""
        workflow = StateGraph(WorkflowState)
        
        # Agregar nodos
        workflow.add_node("parse_command", self._parse_command_node)
        workflow.add_node("validate", self._validate_node)
        workflow.add_node("execute_edit", self._execute_edit_node)
        workflow.add_node("save_result", self._save_result_node)
        
        # Definir flujo
        workflow.set_entry_point("parse_command")
        workflow.add_edge("parse_command", "validate")
        workflow.add_edge("validate", "execute_edit")
        workflow.add_edge("execute_edit", "save_result")
        workflow.add_edge("save_result", END)
        
        return workflow.compile()
    
    async def _parse_command_node(self, state: WorkflowState) -> WorkflowState:
        """Nodo para parsear el comando"""
        state["step"] = "parsing"
        # La lógica de parsing ya está en el use case
        return state
    
    async def _validate_node(self, state: WorkflowState) -> WorkflowState:
        """Nodo para validar el comando"""
        state["step"] = "validating"
        # La validación ya está en el use case
        return state
    
    async def _execute_edit_node(self, state: WorkflowState) -> WorkflowState:
        """Nodo para ejecutar la edición"""
        state["step"] = "executing"
        try:
            result = await self._edit_use_case.execute(
                state["video_id"],
                state["user_prompt"]
            )
            state["edit_result"] = result
        except Exception as e:
            state["error"] = str(e)
        return state
    
    async def _save_result_node(self, state: WorkflowState) -> WorkflowState:
        """Nodo para guardar el resultado"""
        state["step"] = "saving"
        # El guardado ya está en el use case
        return state
    
    async def run(self, video_id: str, user_prompt: str) -> EditResult:
        """Ejecuta el workflow"""
        initial_state: WorkflowState = {
            "video_id": video_id,
            "user_prompt": user_prompt,
            "edit_command": None,
            "edit_result": None,
            "error": None,
            "step": "initial"
        }
        
        final_state = await self._graph.ainvoke(initial_state)
        
        if final_state.get("error"):
            raise Exception(final_state["error"])
        
        return final_state.get("edit_result")


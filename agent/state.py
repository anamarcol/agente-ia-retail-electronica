from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    cliente_validado: bool
    identificacion: str | None
    nombre_cliente: str | None
    esperando_nombre: bool
    producto_interes: str | None
    presupuesto: float | None
    ultimo_pedido: str | None
    direccion_entrega: str | None
    necesita_humano: bool
    motivo_escalamiento: str | None
    productos_consultados: list[str]
    intent: str | None
    flow: dict | None
    garantia_flow: dict | None
    salir: bool

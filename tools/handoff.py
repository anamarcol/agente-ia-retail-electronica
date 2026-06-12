from langchain_core.tools import tool

@tool
def escalar_a_humano(motivo: str):
    """
    Escala la conversación a un asesor humano.

    Utiliza esta herramienta cuando:
    - el cliente desea finalizar una compra
    - solicita atención humana
    - existe un reclamo complejo
    - se requiere una validación manual
    """

    return {
        "estado": "escalado",
        "motivo": motivo,
        "mensaje": "La conversación fue transferida a un asesor humano."
    }
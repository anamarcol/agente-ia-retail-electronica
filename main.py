from dotenv import load_dotenv
load_dotenv()

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import MemorySaver
from agent.graph import graph
from tools.normalizer import normalizar_respuesta
from data.data_loader import append_json_record
from datetime import datetime

memory = MemorySaver()

app = graph.compile(checkpointer=memory)

THREAD_ID = "cliente-001"

config = {
    "configurable": {
        "thread_id": THREAD_ID
    }
}

print("Agente Retail IA iniciado.")
print("Escribe 'salir' para terminar.\n")

response = {"messages": []}
primer_turno = True

while True:
    pregunta = input("Cliente: ")

    if pregunta.lower() == "salir":
        break

    entrada = {
        "messages": [HumanMessage(content=pregunta)],
    }

    if primer_turno:
        entrada.update(
            {
                "cliente_validado": False,
                "identificacion": None,
                "nombre_cliente": None,
                "esperando_nombre": False,
                "producto_interes": None,
                "presupuesto": None,
                "ultimo_pedido": None,
                "direccion_entrega": None,
                "necesita_humano": False,
                "motivo_escalamiento": None,
                "productos_consultados": [],
                "intent": None,
                "flow": None,
                "garantia_flow": None,
                "salir": False,
            }
        )
        primer_turno = False

    response = app.invoke(
        entrada,
        config=config
    )

    respuesta_agente = normalizar_respuesta(response["messages"][-1])
    print("Agente:", respuesta_agente)

    append_json_record(
        "conversaciones.json",
        {
            "thread_id": THREAD_ID,
            "fecha": datetime.now().isoformat(timespec="seconds"),
            "cliente": pregunta,
            "agente": respuesta_agente,
            "nombre_cliente": response.get("nombre_cliente"),
            "intent": response.get("intent"),
            "producto_interes": response.get("producto_interes"),
            "presupuesto": response.get("presupuesto"),
        },
    )

    if response.get("salir"):
        break

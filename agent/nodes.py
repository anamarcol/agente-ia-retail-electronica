from dotenv import load_dotenv
load_dotenv()

import re
from langchain_core.messages import SystemMessage, AIMessage
from agent.prompts import SYSTEM_PROMPT
from agent.llm_factory import get_llm
from agent.router import detectar_intencion
from agent.customer_flow import customer_registration, iniciar_registro

llm = get_llm()

from tools.catalogo import consultar_catalogo, comparar_productos, recomendar_producto
from tools.pedidos import consultar_estado_pedido, consultar_fecha_entrega, actualizar_direccion
from tools.garantias import consultar_estado_garantia, registrar_solicitud_garantia
from tools.handoff import escalar_a_humano

TOOLS = [
    consultar_catalogo,
    comparar_productos,
    recomendar_producto,
    consultar_estado_pedido,
    consultar_fecha_entrega,
    actualizar_direccion,
    consultar_estado_garantia,
    registrar_solicitud_garantia,
    escalar_a_humano,
]

llm_with_tools = llm.bind_tools(TOOLS)

PALABRAS_HANDOFF = [
    "asesor",
    "agente",
    "humano",
    "persona",
    "representante",
]

PALABRAS_REGISTRO_GARANTIA = [
    "solicitar garantia",
    "solicitar garantía",
    "registrar garantia",
    "registrar garantía",
    "crear garantia",
    "crear garantía",
    "nueva garantia",
    "nueva garantía",
]

PALABRAS_FALLA_GARANTIA = [
    "dejó de encender",
    "dejo de encender",
    "no enciende",
    "falló",
    "fallo",
    "dañado",
    "dañada",
    "garantía",
    "garantia",
]

PALABRAS_RIESGO_GARANTIA = [
    "humo",
    "quemado",
    "quemada",
    "bateria inflada",
    "batería inflada",
    "datos",
    "fraude",
    "reincidente",
]

PRODUCTOS_GARANTIA = {
    "televisor": "Televisor",
    "tv": "Televisor",
    "pc": "PC",
    "computador": "PC",
    "portatil": "Portátil",
    "portátil": "Portátil",
    "macbook": "MacBook Air M2",
    "lenovo": "Lenovo ThinkPad E14",
}


def es_registro_garantia(mensaje):
    mensaje = mensaje.lower()
    return any(frase in mensaje for frase in PALABRAS_REGISTRO_GARANTIA)


def es_gestion_garantia(mensaje):
    mensaje = mensaje.lower()
    menciona_garantia = "garantia" in mensaje or "garantía" in mensaje
    menciona_falla = any(frase in mensaje for frase in PALABRAS_FALLA_GARANTIA)
    return es_registro_garantia(mensaje) or (menciona_garantia and menciona_falla)


def limpiar_campo(texto):
    texto = texto.replace("\\", " ")
    texto = re.sub(r"\s+", " ", texto)
    return texto.strip(" .,!¡¿?")


def extraer_identificacion(texto):
    coincidencia = re.search(r"\b\d{4,11}\b", texto)
    if not coincidencia:
        return None
    return coincidencia.group(0)


def quitar_identificacion(texto, identificacion):
    if not identificacion:
        return texto
    return limpiar_campo(texto.replace(identificacion, ""))


def extraer_producto_garantia(texto):
    texto_normalizado = texto.lower()
    for palabra, producto in PRODUCTOS_GARANTIA.items():
        if palabra in texto_normalizado:
            return producto

    coincidencia = re.search(
        r"\bmi\s+(.+?)(?:\s+dejó|\s+dejo|\s+no\s+enciende|\s+tiene|\s+con|\s+por|$)",
        texto_normalizado,
    )
    if coincidencia:
        return limpiar_campo(coincidencia.group(1)).title()

    return None


def extraer_motivo_garantia(texto, identificacion=None):
    texto = quitar_identificacion(texto, identificacion)
    texto_normalizado = texto.lower()

    if not any(palabra in texto_normalizado for palabra in PALABRAS_RIESGO_GARANTIA):
        if re.search(r"\bno\s+enciende\b", texto_normalizado):
            return "No enciende"
        if re.search(r"\bdej[oó]\s+de\s+encender\b", texto_normalizado):
            return "Dejó de encender"

    texto = re.sub(
        r"\b(tiene\s+garant[ií]a|garant[ií]a|quiero|solicitar|solicito|solicitud|registrar|crear|nueva|c[oó]mo)\b",
        " ",
        texto,
        flags=re.IGNORECASE,
    )
    texto = limpiar_campo(texto)
    texto = re.sub(r"\b(y|con|por)\s*$", "", texto, flags=re.IGNORECASE)
    texto = limpiar_campo(texto)
    if len(texto) < 4:
        return None
    return texto


def iniciar_garantia_flow():
    return {
        "estado": "datos",
        "datos": {},
    }


def respuesta_caso_garantia(resultado, cobertura, nombre_cliente=None):
    saludo = f"{nombre_cliente}, " if nombre_cliente else ""
    respuesta = (
        f"Listo, {saludo}validé la cobertura de garantía y registré el caso.\n"
        f"- Garantía: {resultado['garantia_id']}\n"
        f"- Cobertura vigente: {'Sí' if cobertura.get('cobertura_vigente') else 'No'}\n"
        f"- Cobertura hasta: {cobertura.get('cobertura_hasta') or 'No registrada'}\n"
        f"- Ticket: {resultado['ticket_id']}\n"
        f"- Producto: {resultado['producto']}\n"
        f"- Motivo: {resultado['motivo']}\n"
        f"- Estado del ticket: Abierto\n"
        f"- Prioridad: {resultado['prioridad']}\n"
    )

    if resultado.get("requiere_asesor"):
        return (
            respuesta
            + "\nEl caso requiere revisión especializada, así que te transfiero con un asesor humano."
        )

    return (
        respuesta
        + "\nEl caso quedó registrado para seguimiento técnico. No requiere transferencia inmediata."
    )


def respuesta_solicitud_garantia(resultado, nombre_cliente=None):
    saludo = f"{nombre_cliente}, " if nombre_cliente else ""
    respuesta = (
        f"Listo, {saludo}no encontré una garantía vigente previa para esos datos, "
        "pero registré la solicitud y generé el ticket de soporte técnico.\n"
        f"- Garantía: {resultado['garantia_id']}\n"
        "- Cobertura vigente: No encontrada\n"
        f"- Ticket: {resultado['ticket_id']}\n"
        f"- Producto: {resultado['producto']}\n"
        f"- Motivo: {resultado['motivo']}\n"
        f"- Estado del ticket: Abierto\n"
        f"- Prioridad: {resultado['prioridad']}\n"
    )

    if resultado.get("requiere_asesor"):
        return (
            respuesta
            + "\nEl caso requiere revisión especializada, así que te transfiero con un asesor humano."
        )

    return (
        respuesta
        + "\nEl caso quedó registrado para seguimiento técnico. No requiere transferencia inmediata."
    )


def respuesta_transferencia_garantia(resultado, nombre_cliente=None):
    saludo = f"{nombre_cliente}, " if nombre_cliente else ""
    return (
        f"Listo, {saludo}registré tu solicitud de garantía y generé el ticket "
        "de soporte técnico.\n"
        f"- Garantía: {resultado['garantia_id']}\n"
        f"- Ticket: {resultado['ticket_id']}\n"
        f"- Producto: {resultado['producto']}\n"
        f"- Motivo: {resultado['motivo']}\n"
        f"- Estado: {resultado['estado']}\n"
        f"- Prioridad: {resultado['prioridad']}\n\n"
        "Ahora te transfiero con un asesor humano para continuar la atención."
    )


def gestionar_registro_garantia(state, mensaje):
    flow = state.get("garantia_flow") or iniciar_garantia_flow()
    datos = flow["datos"]

    identificacion = extraer_identificacion(mensaje)
    producto = extraer_producto_garantia(mensaje)
    motivo = extraer_motivo_garantia(mensaje, identificacion)

    if not datos.get("producto") and not producto:
        candidato_producto = quitar_identificacion(mensaje, identificacion)
        if (
            candidato_producto
            and not identificacion
            and not es_gestion_garantia(candidato_producto)
            and len(candidato_producto) <= 80
        ):
            producto = limpiar_campo(candidato_producto).title()
            motivo = None

    if producto:
        datos["producto"] = producto
    if motivo:
        datos["motivo"] = motivo
    if identificacion:
        datos["identificacion"] = identificacion

    faltantes = []
    if not datos.get("producto"):
        faltantes.append("el producto")
    if not datos.get("motivo"):
        faltantes.append("el motivo de la solicitud")
    if not datos.get("identificacion"):
        faltantes.append("tu número de identificación")

    if faltantes:
        return {
            "messages": state["messages"] + [
                AIMessage(
                    content=(
                        "Para validar la cobertura y registrar el caso todavía necesito "
                        + " y ".join(faltantes)
                        + "."
                    )
                )
            ],
            "garantia_flow": flow,
        }

    cobertura = consultar_estado_garantia.invoke(
        {
            "producto": datos["producto"],
            "identificacion": datos["identificacion"],
        }
    )

    if isinstance(cobertura, str):
        resultado = registrar_solicitud_garantia.invoke(
            {
                "producto": datos["producto"],
                "motivo": datos["motivo"],
                "identificacion": datos["identificacion"],
            }
        )

        if isinstance(resultado, str):
            return {
                "messages": state["messages"] + [AIMessage(content=resultado)],
                "garantia_flow": flow,
            }

        return {
            "messages": state["messages"] + [
                AIMessage(
                    content=respuesta_solicitud_garantia(
                        resultado,
                        state.get("nombre_cliente"),
                    )
                )
            ],
            "garantia_flow": None,
            "state": "HANDOFF" if resultado.get("requiere_asesor") else None,
            "necesita_humano": resultado.get("requiere_asesor", False),
            "motivo_escalamiento": (
                "Caso complejo de garantía"
                if resultado.get("requiere_asesor")
                else None
            ),
            "salir": resultado.get("requiere_asesor", False),
        }

    if not cobertura.get("cobertura_vigente"):
        return {
            "messages": state["messages"] + [
                AIMessage(
                    content=(
                        f"Validé la garantía {cobertura.get('garantia_id')} para "
                        f"{cobertura.get('producto')}, pero no aparece con cobertura vigente. "
                        "No registraré ticket de garantía automáticamente; si deseas, puedo "
                        "transferirte con un asesor para revisión manual."
                    )
                )
            ],
            "garantia_flow": None,
        }

    resultado = registrar_solicitud_garantia.invoke(
        {
            "producto": datos["producto"],
            "motivo": datos["motivo"],
            "identificacion": datos["identificacion"],
            "garantia_id": cobertura["garantia_id"],
        }
    )

    if isinstance(resultado, str):
        return {
            "messages": state["messages"] + [AIMessage(content=resultado)],
            "garantia_flow": flow,
        }

    return {
        "messages": state["messages"] + [
            AIMessage(
                content=respuesta_caso_garantia(
                    resultado,
                    cobertura,
                    state.get("nombre_cliente"),
                )
            )
        ],
        "garantia_flow": None,
        "state": "HANDOFF" if resultado.get("requiere_asesor") else None,
        "necesita_humano": resultado.get("requiere_asesor", False),
        "motivo_escalamiento": (
            "Caso complejo de garantía"
            if resultado.get("requiere_asesor")
            else None
        ),
        "salir": resultado.get("requiere_asesor", False),
    }


def construir_prompt_sistema(state):
    nombre_cliente = state.get("nombre_cliente")

    if not nombre_cliente:
        return SYSTEM_PROMPT

    return (
        f"{SYSTEM_PROMPT}\n\n"
        f"Contexto de memoria de esta sesion:\n"
        f"- El cliente se llama {nombre_cliente}.\n"
        f"Usa su nombre de forma natural cuando sea util."
    )


# =========================
# CIERRE REAL DEL SISTEMA
# =========================
def transferir_a_humano():
    print("\n🚨 Transfiriendo con un asesor humano...")
    raise SystemExit


# =========================
# CHATBOT
# =========================
def chatbot(state):
    try:
        mensaje = state["messages"][-1].content.strip()

        if not mensaje:
            return state

        # 🔴 SI YA ESTÁ EN HANDOFF → NO HACES NADA MÁS
        if state.get("state") == "HANDOFF":
            return {
                "messages": state["messages"],
                "salir": True
            }

        if any(palabra in mensaje.lower() for palabra in PALABRAS_HANDOFF):
            nombre_cliente = state.get("nombre_cliente")
            saludo = f", {nombre_cliente}" if nombre_cliente else ""
            return {
                "messages": state["messages"] + [
                    AIMessage(
                        content=(
                            f"Entiendo{saludo}. Te transferiré con un asesor humano. "
                            "Finalizo esta conversación para que el equipo de soporte continúe la atención."
                        )
                    )
                ],
                "state": "HANDOFF",
                "necesita_humano": True,
                "motivo_escalamiento": mensaje,
                "salir": True,
            }

        intent = detectar_intencion(mensaje)
        state["intent"] = intent

        REQUIERE_CLIENTE = ["accion"]

        flow = state.get("flow")

        # =========================
        # MEMORIA BASICA: NOMBRE
        # =========================
        if not state.get("nombre_cliente") and not flow:
            return {
                "messages": state["messages"] + [
                    AIMessage(
                        content=(
                            "¡Hola! Antes de continuar, "
                            "¿me compartes tu nombre?"
                        )
                    )
                ],
                "esperando_nombre": True,
            }

        if state.get("nombre_cliente") and state.get("esperando_nombre"):
            nombre_cliente = state["nombre_cliente"]
            return {
                "messages": state["messages"] + [
                    AIMessage(
                        content=(
                            f"Gracias, {nombre_cliente}. "
                            "¿En qué producto o solicitud te puedo ayudar?"
                        )
                    )
                ],
                "esperando_nombre": False,
            }

        # =========================
        # FLUJO NUEVA GARANTIA
        # =========================
        if state.get("garantia_flow") or es_gestion_garantia(mensaje):
            return gestionar_registro_garantia(state, mensaje)


        # =========================
        # FLUJO REGISTRO ACTIVO
        # =========================
        if flow and flow.get("estado") not in [None, "completado"]:

            state["flow"], respuesta = customer_registration(flow, mensaje)

            # aún no termina
            if state["flow"]["estado"] != "completado":
                return {
                    "messages": state["messages"] + [AIMessage(content=respuesta)],
                    "flow": state["flow"]
                }

            # =========================
            # FIN DE REGISTRO (CLAVE)
            # =========================
            state["state"] = "HANDOFF"
            state["cliente_validado"] = True

            resultado = state["flow"].get("resultado")

            if resultado == "existente":
                print("\n👤 Cliente existente validado correctamente\n")

            elif resultado == "nuevo":
                print("\n🆕 Nuevo cliente registrado correctamente\n")

            else:
                print("\n✅ Registro completado\n")

            transferir_a_humano()

        # =========================
        # INICIO REGISTRO
        # =========================
        if intent in REQUIERE_CLIENTE and not state.get("cliente_validado", False):

            if not state.get("flow"):
                state["flow"] = iniciar_registro()

            state["flow"], respuesta = customer_registration(state["flow"], mensaje)

            if state["flow"]["estado"] != "completado":
                return {
                    "messages": state["messages"] + [AIMessage(content=respuesta)],
                    "flow": state["flow"]
                }

            # FIN DESDE INICIO
            state["state"] = "HANDOFF"
            state["cliente_validado"] = True

            print("\n✅ Registro completado desde inicio → HANDOFF\n")
            transferir_a_humano()


        # =========================
        # LLM NORMAL
        # =========================
        response = llm_with_tools.invoke(
            [SystemMessage(content=construir_prompt_sistema(state))] + state["messages"]
        )

        return {
            "messages": state["messages"] + [response]
        }


    except SystemExit:
        raise

    except Exception as e:
        print(f"\nERROR: {e}\n")
        return {
            "messages": state["messages"] + [
                AIMessage(content="Error temporal del sistema.")
            ]
        }

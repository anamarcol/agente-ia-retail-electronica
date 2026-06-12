from langchain_core.tools import tool
from data.data_loader import load_json, save_json
from datetime import date


MOTIVOS_COMPLEJOS = [
    "humo",
    "quemado",
    "quemada",
    "explosion",
    "explosión",
    "bateria inflada",
    "batería inflada",
    "datos",
    "fraude",
    "reincidente",
]


def generar_id(prefijo, registros):
    return f"{prefijo}-{len(registros) + 1:03d}"


def normalizar(texto: str):
    return (texto or "").strip().lower()


def buscar_cliente_id_por_identificacion(identificacion: str):
    if not identificacion:
        return None

    clientes = load_json("clientes.json")
    cliente = next(
        (
            c
            for c in clientes
            if c.get("identificacion") == identificacion
        ),
        None
    )
    if not cliente:
        return None
    return cliente.get("cliente_id")


def es_caso_complejo(motivo: str):
    motivo = motivo.lower()
    return any(palabra in motivo for palabra in MOTIVOS_COMPLEJOS)


def garantia_tiene_cobertura(garantia):
    cobertura_hasta = garantia.get("cobertura_hasta")
    if not cobertura_hasta:
        return None
    return cobertura_hasta >= date.today().isoformat()


def es_garantia_base(garantia):
    return garantia.get("cobertura_hasta") is not None

@tool
def consultar_estado_garantia(
    garantia_id: str = "",
    producto: str = "",
    identificacion: str = "",
):
    """
    Consulta el estado y cobertura de una garantía por garantía, producto o identificación.
    """

    if not garantia_id and not producto and not identificacion:
        return "Para validar la garantía necesito el número de garantía, producto o identificación del cliente."

    garantias = load_json("garantias.json")
    cliente_id = buscar_cliente_id_por_identificacion(identificacion)

    candidatas = [
        g
        for g in garantias
        if (
            garantia_id
            and normalizar(g["garantia_id"]) == normalizar(garantia_id)
        )
        or (
            producto
            and normalizar(g["producto"]) == normalizar(producto)
        )
        or (
            cliente_id
            and g.get("cliente_id") == cliente_id
        )
    ]

    if producto and cliente_id:
        candidatas = [
            g
            for g in candidatas
            if normalizar(g["producto"]) == normalizar(producto)
            and g.get("cliente_id") == cliente_id
        ]

    candidatas_base = [
        g
        for g in candidatas
        if es_garantia_base(g)
    ]
    garantia = next(iter(candidatas_base or candidatas), None)

    if not garantia:
        return "Garantía no encontrada"

    respuesta = dict(garantia)
    respuesta["cobertura_vigente"] = garantia_tiene_cobertura(garantia)
    return respuesta


@tool
def registrar_solicitud_garantia(
    producto: str,
    motivo: str,
    identificacion: str,
    garantia_id: str = "",
):
    """
    Registra una solicitud de garantía y genera un ticket de soporte técnico.
    """

    garantias = load_json("garantias.json")
    tickets = load_json("tickets_soporte.json")
    cliente_id = buscar_cliente_id_por_identificacion(identificacion)
    complejo = es_caso_complejo(motivo)

    if not identificacion:
        return "Para registrar una garantía nueva necesito la identificación del cliente."

    if not cliente_id:
        return (
            "No encontré un cliente con esa identificación. "
            "Antes de registrar el caso necesito validar o registrar al cliente."
        )

    garantia_existente = next(
        (
            g
            for g in garantias
            if garantia_id
            and normalizar(g["garantia_id"]) == normalizar(garantia_id)
        ),
        None,
    )
    nueva_garantia_id = garantia_id or generar_id("GAR", garantias)
    ticket_id = generar_id(
        "SOP",
        tickets,
    )

    if garantia_existente:
        garantia_existente["estado"] = "Caso registrado"
        garantia_existente["ticket_id"] = ticket_id
        garantia_existente["ultimo_motivo"] = motivo
        garantia_existente["requiere_asesor"] = complejo
    else:
        solicitud = {
            "garantia_id": nueva_garantia_id,
            "cliente_id": cliente_id,
            "identificacion": identificacion,
            "producto": producto,
            "motivo": motivo,
            "estado": "Registrada",
            "cobertura_hasta": None,
            "ticket_id": ticket_id,
            "requiere_asesor": complejo,
        }
        garantias.append(solicitud)

    ticket = {
        "ticket_id": ticket_id,
        "garantia_id": nueva_garantia_id,
        "cliente_id": cliente_id,
        "identificacion": identificacion,
        "producto": producto,
        "motivo": motivo,
        "estado": "Abierto",
        "prioridad": "Alta" if complejo else "Media",
        "requiere_asesor": complejo,
    }
    tickets.append(ticket)

    save_json("garantias.json", garantias)
    save_json("tickets_soporte.json", tickets)

    return {
        "garantia_id": nueva_garantia_id,
        "ticket_id": ticket_id,
        "producto": producto,
        "motivo": motivo,
        "estado": "Registrada",
        "identificacion": identificacion,
        "prioridad": ticket["prioridad"],
        "requiere_asesor": complejo,
        "mensaje": (
            "Caso registrado y ticket de soporte generado."
        ),
    }

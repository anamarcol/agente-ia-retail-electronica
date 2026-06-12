from langchain_core.tools import tool
from data.data_loader import load_json, save_json


def buscar_cliente_id_por_identificacion(identificacion: str):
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


def buscar_pedido(pedido_id: str = "", identificacion: str = ""):
    pedidos = load_json("pedidos.json")

    if pedido_id:
        pedido = next(
            (
                p
                for p in pedidos
                if p["pedido_id"].lower() == pedido_id.lower()
            ),
            None
        )
        return pedido, pedidos

    if identificacion:
        cliente_id = buscar_cliente_id_por_identificacion(identificacion)
        if not cliente_id:
            return None, pedidos

        pedidos_cliente = [
            p
            for p in pedidos
            if p.get("cliente_id") == cliente_id
        ]
        if pedidos_cliente:
            return pedidos_cliente[-1], pedidos

    return None, pedidos

@tool
def consultar_estado_pedido(pedido_id: str = "", identificacion: str = ""):
    """
    Consulta el estado actual de un pedido por número de pedido o identificación.
    """

    if not pedido_id and not identificacion:
        return "Para consultar el estado necesito el número de pedido o la identificación del cliente."

    pedido, _ = buscar_pedido(pedido_id, identificacion)
    if not pedido:
        return "Pedido no encontrado"

    return {
        "pedido_id": pedido["pedido_id"],
        "producto": pedido["producto"],
        "estado": pedido["estado"],
        "fecha_entrega": pedido["fecha_entrega"],
        "direccion": pedido["direccion"],
    }


@tool
def consultar_fecha_entrega(pedido_id: str = "", identificacion: str = ""):
    """
    Consulta la fecha estimada de entrega por número de pedido o identificación.
    """

    if not pedido_id and not identificacion:
        return "Para consultar la entrega necesito el número de pedido o la identificación del cliente."

    pedido, _ = buscar_pedido(pedido_id, identificacion)
    if not pedido:
        return "Pedido no encontrado"

    return {
        "pedido_id": pedido["pedido_id"],
        "producto": pedido["producto"],
        "estado": pedido["estado"],
        "fecha_entrega": pedido["fecha_entrega"],
        "direccion": pedido["direccion"],
    }


@tool
def actualizar_direccion(pedido_id: str = "", nueva_direccion: str = "", identificacion: str = ""):
    """
    Actualiza la dirección de entrega de un pedido en pedidos.json.
    """

    if not nueva_direccion:
        return "Necesito la nueva dirección de entrega."

    if not pedido_id and not identificacion:
        return "Para actualizar la dirección necesito el número de pedido o la identificación del cliente."

    pedido, pedidos = buscar_pedido(pedido_id, identificacion)
    if not pedido:
        return "Pedido no encontrado"

    if pedido["estado"].lower() == "entregado":
        return "No es posible actualizar la dirección porque el pedido ya fue entregado."

    pedido["direccion"] = nueva_direccion
    save_json("pedidos.json", pedidos)

    return {
        "pedido_id": pedido["pedido_id"],
        "direccion_actualizada": nueva_direccion,
        "mensaje": "Dirección actualizada exitosamente."
    }

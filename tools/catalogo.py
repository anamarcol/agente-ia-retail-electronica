from langchain_core.tools import tool
from data.data_loader import load_json
import json

@tool
def consultar_catalogo(categoria: str = ""):
    """
    Consulta productos disponibles por categoría.
    """
    productos = load_json("productos.json")
    if not categoria:
        return json.dumps(
            productos,
            ensure_ascii=False
        )
    resultado = [
        p
        for p in productos
        if p["categoria"].lower() == categoria.lower()
    ]
    return json.dumps(
        resultado,
        ensure_ascii=False
    )

@tool
def comparar_productos(nombre_producto_1: str, nombre_producto_2: str):
    """
    Compara dos productos por nombre.
    """

    productos = load_json("productos.json")
    producto_1 = next(
        (
            p
            for p in productos
            if p["nombre"].lower() == nombre_producto_1.lower()
        ),
        None,
    )

    producto_2 = next(
        (
            p
            for p in productos
            if p["nombre"].lower() == nombre_producto_2.lower()
        ),
        None,
    )

    if not producto_1 or not producto_2:
        return "No fue posible encontrar ambos productos."
    return json.dumps(
        {
            "producto_1": producto_1,
            "producto_2": producto_2
        },
        ensure_ascii=False
    )


@tool
def recomendar_producto(
    necesidad: str,
    presupuesto: float = 99999999
):
    """
    Recomienda productos según necesidad y presupuesto.
    """
    productos = load_json("productos.json")
    necesidad = necesidad.lower()
    candidatos = []
    for producto in productos:
        coincide_nombre = (
            necesidad in producto["nombre"].lower()
        )
        coincide_categoria = (
            producto["categoria"].lower() in necesidad
        )
        coincide_uso = any(
            uso.lower() in necesidad
            for uso in producto["uso"]
        )
        if (
            coincide_nombre
            or coincide_categoria
            or coincide_uso
        ) and producto["precio"] <= presupuesto:

            candidatos.append(producto)
    if not candidatos:
        return (
            "No se encontraron productos "
            "que cumplan los criterios."
        )

    return candidatos
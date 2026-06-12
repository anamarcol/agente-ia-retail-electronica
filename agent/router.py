def detectar_intencion(texto: str) -> str:
    texto = texto.lower()

    if any(x in texto for x in ["comprar", "finalizar", "pagar", "quiero esa"]):
        return "accion"

    if any(x in texto for x in ["pedido", "estado", "garantia", "dirección", "direccion"]):
        return "postventa"

    if any(x in texto for x in ["macbook", "laptop", "iphone", "recomendar", "comparar"]):
        return "consideracion"

    return "consulta"
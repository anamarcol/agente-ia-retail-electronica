import re


PATRON_NOMBRE = re.compile(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ ]{2,80}$")
PATRONES_PRESENTACION = [
    re.compile(
        r"\b(?:me llamo|mi nombre es|soy)\s+([A-Za-zÁÉÍÓÚáéíóúÑñ ]{2,80})",
        re.IGNORECASE,
    ),
]


def limpiar_nombre(nombre):
    nombre = re.split(
        r"\b(?:y|quiero|busco|necesito|me interesa|estoy)\b",
        nombre,
        maxsplit=1,
        flags=re.IGNORECASE,
    )[0]
    nombre = re.sub(r"\s+", " ", nombre).strip(" .,!¡¿?")
    return nombre.title()


def extraer_nombre(texto):
    texto = texto.strip()

    for patron in PATRONES_PRESENTACION:
        coincidencia = patron.search(texto)
        if coincidencia:
            nombre = limpiar_nombre(coincidencia.group(1))
            if PATRON_NOMBRE.match(nombre):
                return nombre

    nombre = limpiar_nombre(texto)
    if PATRON_NOMBRE.match(nombre) and 1 <= len(nombre.split()) <= 4:
        return nombre

    return None


def actualizar_contexto(state):
    contenido = state["messages"][-1].content
    ultimo_mensaje = contenido.lower()
    updates = {}
    presupuesto = re.search(r"(\d+)\s*millones?", ultimo_mensaje)

    if not state.get("nombre_cliente"):
        nombre = None

        if state.get("esperando_nombre"):
            nombre = extraer_nombre(contenido)
        else:
            for patron in PATRONES_PRESENTACION:
                coincidencia = patron.search(contenido)
                if coincidencia:
                    nombre = extraer_nombre(coincidencia.group(0))
                    break

        if nombre:
            updates["nombre_cliente"] = nombre

    if presupuesto:
        updates["presupuesto"] = float(
            presupuesto.group(1)
        ) * 1000000
    if "macbook" in ultimo_mensaje:
        updates["producto_interes"] = "MacBook Air M2"
    if "lenovo" in ultimo_mensaje:
        updates["producto_interes"] = "Lenovo ThinkPad E14"
    if "buenos aires" in ultimo_mensaje:
        updates["direccion_entrega"] = "Buenos Aires, Medellín"

    return updates

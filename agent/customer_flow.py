import re
from data.data_loader import load_json, save_json


def generar_cliente_id(clientes):
    return f"CLI-{len(clientes) + 1:03d}"


def iniciar_registro():
    return {
        "estado": "identificacion",
        "datos": {},
        "first_message": True,
        "finalizado": False,
        "transferir_humano": False,
        "resultado": None
    }


def customer_registration(flow, mensaje_usuario):

    estado = flow["estado"]
    datos = flow["datos"]

    # =========================
    # MENSAJE INICIAL
    # =========================
    if flow.get("first_message", False):
        flow["first_message"] = False
        return flow, (
            "Para continuar necesito validar tus datos.\n"
            "Empecemos con tu número de identificación (CC, TI, PPT)."
        )

    # =========================
    # IDENTIFICACIÓN
    # =========================
    if estado == "identificacion":

        if not mensaje_usuario.isdigit():
            return flow, "La identificación debe contener solo números."

        if len(mensaje_usuario) < 4 or len(mensaje_usuario) > 11:
            return flow, "La identificación debe tener entre 4 y 11 dígitos."

        clientes = load_json("clientes.json")
        cliente = next(
            (
                c
                for c in clientes
                if c["identificacion"] == mensaje_usuario
            ),
            None
        )

        datos["identificacion"] = mensaje_usuario

        # 👇 cliente existente = flujo termina
        if cliente:
            datos["cliente_id"] = cliente.get("cliente_id")
            datos["nombre_completo"] = cliente.get("nombre")
            flow["estado"] = "completado"
            flow["finalizado"] = True
            flow["transferir_humano"] = True
            flow["resultado"] = "existente" 
            return flow, "Cliente frecuente encontrado."

        flow["estado"] = "nombre"
        return flow, "¿Cuál es tu nombre completo?"

    # =========================
    # NOMBRE
    # =========================
    elif estado == "nombre":
        patron = r"^[A-Za-zÁÉÍÓÚáéíóúÑñ ]{1,100}$"

        if not re.match(patron, mensaje_usuario):
            return flow, "Nombre inválido. Solo letras y espacios."

        datos["nombre_completo"] = mensaje_usuario
        flow["estado"] = "telefono"
        return flow, "¿Cuál es tu teléfono?"

    # =========================
    # TELÉFONO
    # =========================
    elif estado == "telefono":

        if not mensaje_usuario.isdigit():
            return flow, "El teléfono debe contener solo números."

        if len(mensaje_usuario) != 10:
            return flow, "El teléfono debe tener exactamente 10 dígitos."

        if mensaje_usuario[0] not in ["3", "6"]:
            return flow, "El teléfono debe iniciar por 3 o 6."

        datos["telefono"] = mensaje_usuario
        flow["estado"] = "correo"
        return flow, "¿Cuál es tu correo electrónico?"

    # =========================
    # CORREO
    # =========================
    elif estado == "correo":

        patron = r"^[^@]+@[^@]+\.[^@]+$"
        if not re.match(patron, mensaje_usuario):
            return flow, "Correo electrónico inválido."

        datos["correo"] = mensaje_usuario
        clientes = load_json("clientes.json")
        nuevo_cliente = {
            "cliente_id": generar_cliente_id(clientes),
            "identificacion": datos["identificacion"],
            "nombre": datos["nombre_completo"],
            "telefono": datos["telefono"],
            "correo": datos["correo"],
        }
        clientes.append(nuevo_cliente)
        save_json("clientes.json", clientes)
        datos["cliente_id"] = nuevo_cliente["cliente_id"]
        flow["estado"] = "completado"
        flow["finalizado"] = True
        flow["transferir_humano"] = True
        flow["resultado"] = "nuevo"
        return flow, "Registro completado correctamente."

    return flow, "Estado de registro inválido."

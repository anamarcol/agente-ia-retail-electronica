def normalizar_respuesta(msg):
    if isinstance(msg, str):
        return msg

    if msg is None:
        return ""

    if hasattr(msg, "content") and isinstance(msg.content, list):
        textos = []
        for part in msg.content:
            if isinstance(part, dict) and "text" in part:
                textos.append(part["text"])
        return " ".join(textos)

    if hasattr(msg, "content"):
        return str(msg.content)

    return str(msg)
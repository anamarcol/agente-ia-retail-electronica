def normalizar_respuesta(msg):

    # 🔥 si ya es string
    if isinstance(msg, str):
        return msg

    # 🔥 si es None
    if msg is None:
        return ""

    # 🔥 Gemini parts list
    if hasattr(msg, "content") and isinstance(msg.content, list):
        textos = []
        for part in msg.content:
            if isinstance(part, dict) and "text" in part:
                textos.append(part["text"])
        return " ".join(textos)

    # 🔥 mensaje normal LangChain
    if hasattr(msg, "content"):
        return str(msg.content)

    return str(msg)
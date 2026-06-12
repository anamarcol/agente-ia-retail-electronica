# Agente IA Retail Electrónica

Agente conversacional para atención al cliente en retail de productos electrónicos. Atiende consultas de catálogo, recomendaciones, pedidos, cambios de dirección, garantías y tickets de soporte usando LangGraph, LangChain Tools y datos mock persistidos en archivos JSON.

## Requisitos

- Python 3.11 o superior.
- Una API key para Gemini o Groq.
- Terminal en Linux, WSL, macOS o Windows con Python instalado.

## Instalación

Desde la raíz del proyecto:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

En Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Si ya tienes un entorno creado, actívalo y ejecuta solamente:

```bash
pip install -r requirements.txt
```

## Variables De Entorno

El proyecto carga variables desde un archivo `.env` mediante `python-dotenv`.

Puedes iniciar desde el archivo de ejemplo:

```bash
cp .env.example .env
```

Configuración con Gemini, proveedor por defecto:

```env
LLM_PROVIDER=gemini
GOOGLE_API_KEY=tu_google_api_key
```

Configuración con Groq:

```env
LLM_PROVIDER=groq
GROQ_API_KEY=tu_groq_api_key
```

Valores aceptados para `LLM_PROVIDER`:

- `gemini`: usa `langchain-google-genai` con el modelo `gemini-2.5-flash`.
- `groq`: usa `langchain_groq` con el modelo `llama-3.1-70b-versatile`.

## Cómo Correr El Proyecto

Con el entorno virtual activo:

```bash
python main.py
```

Si tu sistema no tiene el comando `python`, usa:

```bash
python3 main.py
```

El programa inicia una conversación por consola:

```text
Agente Retail IA iniciado.
Escribe 'salir' para terminar.
```

Para cerrar la conversación:

```text
salir
```

## Prueba Rápida

Flujo básico:

```text
Cliente: Hola
Agente: ¡Hola! Antes de continuar, ¿me compartes tu nombre?

Cliente: Sara
Agente: Gracias, Sara. ¿En qué producto o solicitud te puedo ayudar?

Cliente: Mi pc está nuevo y no enciende, cómo solicito una garantía?
Agente: Para validar la cobertura y registrar el caso todavía necesito tu número de identificación.

Cliente: 1020222529
Agente: Listo, Sara, no encontré una garantía vigente previa para esos datos, pero registré la solicitud y generé el ticket de soporte técnico.
```

## Verificación De Sintaxis

Para revisar que los módulos compilen sin ejecutar el chat:

```bash
python3 -m compileall agent main.py tools data
```

## Datos Del Proyecto

Los datos se guardan en archivos JSON dentro de `data/`:

- `data/clientes.json`: clientes registrados.
- `data/productos.json`: catálogo de productos.
- `data/pedidos.json`: pedidos, estados, fechas y direcciones.
- `data/garantias.json`: garantías y solicitudes registradas.
- `data/tickets_soporte.json`: tickets técnicos generados.
- `data/conversaciones.json`: historial de conversaciones por consola.

Durante las pruebas, los cambios de clientes, garantías, tickets, direcciones y conversaciones se escriben directamente en esos archivos.

## Estructura Principal

- `main.py`: entrada por consola.
- `agent/graph.py`: definición del grafo de LangGraph.
- `agent/nodes.py`: lógica principal del chatbot y flujo de garantías.
- `agent/context.py`: extracción de contexto desde los mensajes.
- `agent/customer_flow.py`: registro y validación de clientes.
- `agent/prompts.py`: prompt del sistema y reglas del agente.
- `tools/catalogo.py`: herramientas de catálogo, comparación y recomendación.
- `tools/pedidos.py`: herramientas de pedidos y direcciones.
- `tools/garantias.py`: herramientas de garantías y tickets.
- `tools/handoff.py`: escalamiento a asesor humano.

## Problemas Comunes

Si aparece `ModuleNotFoundError`, revisa que el entorno virtual esté activo y que hayas ejecutado `pip install -r requirements.txt`.

Si aparece un error de credenciales, revisa que `.env` tenga la API key correspondiente al proveedor seleccionado en `LLM_PROVIDER`.

# Agente IA Retail Electrónica

Este proyecto implementa un agente conversacional para retail de productos electrónicos. El agente atiende ventas, pedidos, garantías y soporte usando LangGraph, LangChain Tools y datos mock persistidos en archivos JSON.

## Funcionalidades

- Recuerda el chat durante la sesión con `MemorySaver`.
- Pide el nombre del cliente y lo guarda en memoria conversacional.
- Consulta catálogo de productos y precios.
- Compara productos.
- Recomienda productos según necesidad y presupuesto.
- Solicita identificación o número de pedido cuando faltan datos para postventa.
- Consulta estado de pedido.
- Consulta fecha estimada de entrega.
- Actualiza dirección de entrega y persiste el cambio en `data/pedidos.json`.
- Valida estado y cobertura de garantía.
- Registra solicitudes de garantía en `data/garantias.json`.
- Genera tickets de soporte técnico en `data/tickets_soporte.json`.
- Escala a asesor humano cuando el caso es complejo.
- Guarda turnos de consola en `data/conversaciones.json`.

## Estructura Principal

- `main.py`: entrada por consola, compila el grafo y guarda el historial en JSON.
- `agent/graph.py`: define el flujo LangGraph.
- `agent/nodes.py`: nodo principal del chatbot, herramientas y memoria del nombre.
- `agent/context.py`: extracción de contexto desde mensajes del usuario.
- `agent/customer_flow.py`: registro/validación de cliente y persistencia en `clientes.json`.
- `agent/prompts.py`: reglas del agente para decidir cuándo usar herramientas.
- `tools/catalogo.py`: herramientas de ventas.
- `tools/pedidos.py`: herramientas de pedidos con lectura/escritura en JSON.
- `tools/garantias.py`: herramientas de garantías y tickets.
- `tools/handoff.py`: herramienta de escalamiento humano.
- `data/*.json`: datos mock persistentes.

## Archivos JSON

- `data/clientes.json`: clientes registrados.
- `data/productos.json`: catálogo de productos.
- `data/pedidos.json`: pedidos, estados, fechas y direcciones.
- `data/garantias.json`: garantías y solicitudes registradas.
- `data/tickets_soporte.json`: tickets técnicos generados.
- `data/conversaciones.json`: historial de turnos ingresados por consola.

## Configuración

Crear un archivo `.env` con el proveedor y credenciales necesarias.

Ejemplo con Gemini:

```bash
LLM_PROVIDER=gemini
GOOGLE_API_KEY=tu_api_key
```

Ejemplo con Groq:

```bash
LLM_PROVIDER=groq
GROQ_API_KEY=tu_api_key
```

## Instalación En WSL

Se recomienda usar entorno virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Cómo Correr

```bash
python3 main.py
```

Para salir:

```text
salir
```

## Ejemplos De Uso

Ventas:

```text
Cliente: Hola
Agente: ¡Hola! Antes de continuar, ¿me compartes tu nombre?

Cliente: Ana
Agente: Gracias, Ana. ¿En qué producto o solicitud te puedo ayudar?

Cliente: Recomiéndame un portátil para oficina de máximo 5 millones
```

Pedidos:

```text
Cliente: Quiero saber el estado de mi pedido PED-001
```

Si falta información:

```text
Cliente: Quiero saber mi pedido
Agente: Para consultar el estado necesito el número de pedido o la identificación del cliente.
```

Garantías:

```text
Cliente: Quiero validar la garantía de mi MacBook Air M2
```

Registro de caso:

```text
Cliente: Mi equipo no enciende, quiero registrar garantía
```

Casos complejos:

```text
Cliente: Mi portátil sacó humo y la batería está inflada
```

En estos casos el agente debe registrar el ticket y escalar a asesor humano.

## Persistencia

Los cambios se guardan directamente en JSON:

- Nuevos clientes desde el flujo de registro: `data/clientes.json`.
- Cambios de dirección: `data/pedidos.json`.
- Solicitudes de garantía: `data/garantias.json`.
- Tickets técnicos: `data/tickets_soporte.json`.
- Conversación por consola: `data/conversaciones.json`.

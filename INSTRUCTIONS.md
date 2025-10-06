
### **Resumen:**

Es una web de dibujo colaborativa. Cada persona que entra ve el mismo dibujo. El dibujo se guarda en el servidor web con un id y podes elegir con un parámetro en la URL un nombre del dibujo. Usa python de backend. Arma el proyecto con todas las instrucciones de instalación de environment y ejecución. La base de datos de dibujos puede ser en ram y se guarda a disco cada un minuto o cuando se apaga el servidor.

La plataforma de dibujo permite crear capas flotantes y dibujar dentro con un lápiz. Las capas flotantes tienen formas poligonales. Un botón + (bien visible) permite iniciar un nuevo polígono, haciendo click o tap, se agregan nodos y luego se puede hacer dragging o borrarlos. Luego se selecciona el modo "dibujo" y se colorea dentro de esa capa. Para elegir otra capa se vuelve al modo "capas" y ahí se puede seleccionar otra capa, editar o crear.

Las herramientas de dibujo requeridas son, lápiz con varias formas y tamaños y colores. Usa un panel largo horizontal en la parte superior de la pantalla para poder elegir iconos qué representan las formas, tamaños y colores. Hay una opción + para agregar colores con un pad xy tipico.

Los shortcuts de teclado permiten seleccionar las capas con los números y la fila de qwerty sirve para visualizar o no las capas en orden, 1 es q, 2 es w, etc.

### **Aplicación Web de Dibujo Colaborativo**

**Objetivo del Proyecto:** Crear una aplicación web de dibujo colaborativo en tiempo real. Los usuarios que accedan a la misma URL verán y podrán editar el mismo lienzo. El backend será en Python y el frontend utilizará HTML, CSS y JavaScript nativo.

**Stack Tecnológico Propuesto:**

  * **Backend:** Python 3.9+ con el framework **FastAPI** (por su alto rendimiento y excelente soporte nativo para WebSockets).
  * **Servidor ASGI:** **Uvicorn** para ejecutar la aplicación FastAPI.
  * **Comunicación en Tiempo Real:** **WebSockets** para la sincronización instantánea de los dibujos entre los clientes.
  * **Frontend:** HTML5 (`<canvas>`), CSS3 y JavaScript (Vanilla JS). No se requieren frameworks de frontend para mantener la simplicidad.
  * **Base de Datos (Persistencia):** Un diccionario de Python en memoria como base de datos principal, con serialización a un archivo (usando `json` o `pickle`) para la persistencia en disco.

-----

### **Estructura del Proyecto (Layout de Directorios)**

```
/collaborative-drawing-app
|
|-- /backend
|   |-- main.py             # Lógica principal de FastAPI, endpoints HTTP y WebSockets
|   |-- persistence.py      # Lógica para guardar/cargar dibujos a disco
|   |-- drawings_db.py      # Módulo para manejar la base de datos en memoria
|   |-- requirements.txt    # Dependencias de Python (fastapi, uvicorn, websockets)
|
|-- /frontend
|   |-- index.html          # Estructura principal de la página
|   |-- /static
|   |   |-- /css
|   |   |   |-- style.css   # Estilos de la aplicación
|   |   |-- /js
|   |   |   |-- main.js     # Lógica de la aplicación principal (entry point)
|   |   |   |-- canvas.js   # Lógica del canvas, herramientas de dibujo, capas
|   |   |   |-- websocket.js# Manejo de la conexión WebSocket con el backend
|   |   |   |-- ui.js       # Lógica de la interfaz de usuario (paneles, botones)
|   |   |-- /assets
|   |       |-- plus_icon.svg
|   |       |-- pencil_icon.svg
|   |       |-- ... (otros iconos para herramientas)
```

-----

### **Plan de Desarrollo por Fases**

#### **Fase 1: Configuración del Entorno y Backend Básico**

1.  **Instrucciones de Entorno:**

      * Crea el directorio del proyecto `collaborative-drawing-app`.
      * Dentro, crea un entorno virtual de Python: `python -m venv venv`.
      * Activa el entorno virtual.
      * Crea el archivo `backend/requirements.txt` con el contenido:
        ```
        fastapi
        uvicorn[standard]
        websockets
        ```
      * Instala las dependencias: `pip install -r backend/requirements.txt`.

2.  **Backend "Hola Mundo":**

      * En `backend/main.py`, crea una instancia básica de FastAPI que sirva el archivo `frontend/index.html`.
      * Configura un endpoint para servir los archivos estáticos (CSS, JS, assets) desde el directorio `/frontend/static`.
      * Asegúrate de que al ejecutar `uvicorn backend.main:app --reload` y abrir `http://127.0.0.1:8000` en el navegador, se muestre una página en blanco (el `index.html` aún vacío).

#### **Fase 2: Interfaz de Dibujo Básica (Single-User)**

1.  **HTML y Canvas:**

      * En `frontend/index.html`, añade un elemento `<canvas>` que ocupe toda la ventana del navegador.
      * Añade el panel de herramientas superior como un `<div>`. Inicialmente, puede estar vacío.

2.  **Lógica de Dibujo en el Frontend:**

      * En `frontend/static/js/canvas.js`, implementa la lógica para dibujar en el canvas con el ratón o el dedo (eventos `mousedown`, `mousemove`, `mouseup`, y sus equivalentes táctiles).
      * Por ahora, solo implementa un lápiz simple de color negro y tamaño fijo.

#### **Fase 3: Implementación de Capas Poligonales**

1.  **Estructura de Datos para Capas:**

      * En `frontend/static/js/canvas.js`, define una clase o estructura de objeto en JavaScript para representar una capa. Debería contener:
          * `id`: Un identificador único.
          * `polygon`: Un array de objetos `{x, y}` que representan los nodos del polígono.
          * `isVisible`: Un booleano para controlar la visibilidad.
          * `drawingData`: Un array de trazos o acciones de dibujo realizadas dentro de esta capa.

2.  **Modos de Interacción ("Capas" y "Dibujo"):**

      * En `frontend/static/js/ui.js`, implementa una variable de estado para controlar el modo actual (`'layer_mode'` o `'draw_mode'`).
      * Añade botones en la UI para cambiar entre estos modos.

3.  **Funcionalidad del Modo "Capas":**

      * Muestra un botón `+` grande y visible en la UI.
      * Al hacer clic en `+`, se entra en un sub-modo de "creación de polígono".
      * Cada clic/tap en el canvas añade un nodo (`{x, y}`) al polígono de la nueva capa.
      * Implementa la capacidad de hacer "drag" en los nodos existentes para moverlos.
      * Implementa una forma de finalizar la creación del polígono (ej. doble clic o presionar "Enter").
      * Permite seleccionar una capa existente haciendo clic dentro de su polígono.

4.  **Funcionalidad del Modo "Dibujo":**

      * Cuando una capa está seleccionada y se cambia a este modo, el dibujo debe quedar restringido al área del polígono de esa capa.
      * **Tip:** Usa la función `context.clip()` de la API del Canvas. Dibuja la ruta del polígono y luego llama a `clip()`. Cualquier dibujo posterior solo será visible dentro de esa ruta.

#### **Fase 4: Colaboración en Tiempo Real con WebSockets**

1.  **Endpoint WebSocket en el Backend:**

      * En `backend/main.py`, crea un endpoint WebSocket (`@app.websocket("/ws/{drawing_id}")`).
      * Implementa una clase `ConnectionManager` para gestionar las conexiones activas para cada sala de dibujo (`drawing_id`). Debe tener métodos para `connect`, `disconnect` y `broadcast`.

2.  **Gestión de Dibujos en Memoria:**

      * En `backend/drawings_db.py`, crea un diccionario global para almacenar el estado de cada dibujo: `drawings_in_memory = {}`.
      * La clave será el `drawing_id` y el valor será un objeto que contenga toda la información del dibujo (lista de capas, datos de dibujo, etc.).

3.  **Comunicación Frontend-Backend:**

      * En `frontend/static/js/websocket.js`, establece una conexión WebSocket con el backend cuando un usuario carga la página, usando un ID de la URL (ej. `ws://127.0.0.1:8000/ws/mi-dibujo`).
      * Cuando un usuario realiza una acción (crea una capa, añade un nodo, dibuja una línea), envía un mensaje JSON al servidor a través del WebSocket.
      * **Formato de Mensaje Sugerido:** `{ "type": "draw_action", "payload": { ... } }`, `{ "type": "create_layer", "payload": { ... } }`.

4.  **Broadcast del Servidor:**

      * Cuando el backend recibe un mensaje de un cliente, actualiza el estado del dibujo en `drawings_in_memory` y luego retransmite (broadcast) ese mismo mensaje a todos los demás clientes conectados a la misma sala (`drawing_id`).
      * El cliente que originó la acción no necesita recibir el broadcast, pero es más simple enviarlo a todos y que cada cliente renderice el cambio.

#### **Fase 5: Panel de Herramientas Avanzado y UI**

1.  **Panel Superior:**

      * En `frontend/index.html` y `frontend/static/css/style.css`, diseña el panel horizontal superior.
      * En `frontend/static/js/ui.js`, añade la lógica para los iconos de herramientas.

2.  **Herramientas de Dibujo:**

      * Implementa selectores para:
          * **Color:** Una paleta de colores predefinidos. Un botón `+` que abra un color picker (puedes implementarlo con dos gradientes en un `<div>` o usar una librería simple).
          * **Tamaño del Pincel:** Varios iconos que representen tamaños diferentes.
          * **Forma del Pincel:** Iconos para pincel redondo, cuadrado, etc.
      * Estas selecciones deben actualizar el estado de la herramienta de dibujo actual en `canvas.js`.

#### **Fase 6: Persistencia de Datos**

1.  **Carga de Dibujos:**

      * Crea un endpoint HTTP en FastAPI (ej. `GET /drawing/{drawing_id}`).
      * Cuando se llama, este endpoint debe verificar si el `drawing_id` existe en `drawings_in_memory`. Si no, intenta cargarlo desde el disco usando el módulo `persistence.py`. Si tampoco existe en disco, crea un dibujo nuevo y vacío.

2.  **Guardado Periódico:**

      * En `backend/persistence.py`, crea una función `save_all_drawings_to_disk()`.
      * En `backend/main.py`, usa `background_tasks` de FastAPI o el módulo `asyncio` para llamar a esta función cada 60 segundos. La función iterará sobre `drawings_in_memory` y guardará cada dibujo en un archivo (ej. `mi-dibujo.json`).

3.  **Guardado al Apagar (Graceful Shutdown):**

      * En `backend/main.py`, añade un manejador de eventos para el apagado (`@app.on_event("shutdown")`).
      * Este manejador debe llamar a la función `save_all_drawings_to_disk()` una última vez para asegurar que no se pierdan los datos más recientes.

#### **Fase 7: Shortcuts de Teclado y Pulido Final**

1.  **Implementación de Shortcuts:**

      * En `frontend/static/js/main.js`, añade un listener de eventos para `keydown` en el objeto `window`.
      * **Selección de Capas:** Si se presiona una tecla numérica (1-9), selecciona la capa correspondiente en el array de capas (ej. '1' selecciona la capa en el índice 0).
      * **Visibilidad de Capas:** Si se presiona una tecla de la fila QWERTY (Q, W, E...), alterna el estado `isVisible` de la capa correspondiente y vuelve a dibujar el canvas. (Q -\> capa 0, W -\> capa 1, etc.).

2.  **Revisión y Refinamiento:**

      * Asegúrate de que la interfaz sea responsiva y utilizable en dispositivos táctiles.
      * Añade feedback visual (ej. resaltar la capa seleccionada, mostrar el tamaño del cursor actual).
      * Realiza pruebas de concurrencia para asegurar que la colaboración funciona sin problemas.

-----

### **Instrucciones Finales de Ejecución para el Usuario**

1.  **Clonar el Repositorio:** `git clone <URL_DEL_REPOSITORIO>`
2.  **Navegar al Directorio:** `cd collaborative-drawing-app`
3.  **Crear y Activar Entorno Virtual:**
      * `python -m venv venv`
      * En Windows: `.\venv\Scripts\activate`
      * En macOS/Linux: `source venv/bin/activate`
4.  **Instalar Dependencias:** `pip install -r backend/requirements.txt`
5.  **Ejecutar el Servidor:** `uvicorn backend.main:app --host 0.0.0.0 --port 8000`
6.  **Acceder a la Aplicación:**
      * Abre tu navegador y ve a `http://localhost:8000/`.
      * Para crear o unirte a una sala de dibujo, usa una URL como `http://localhost:8000/drawing/mi-primer-dibujo`.
      * Comparte esa URL con otros para colaborar.
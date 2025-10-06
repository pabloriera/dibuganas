# Collaborative Drawing App / Dibuganas

Una aplicación web de dibujo colaborativo en tiempo real donde múltiples usuarios pueden crear y editar el mismo dibujo simultáneamente usando capas poligonales.

## 🎨 Características

- **Dibujo Colaborativo en Tiempo Real**: Múltiples usuarios pueden trabajar en el mismo dibujo simultáneamente
- **Capas Poligonales**: Crea capas con formas poligonales personalizadas
- **Herramientas de Dibujo**: Lápiz con diferentes tamaños, colores personalizables y borrador
- **Persistencia Automática**: Los dibujos se guardan automáticamente cada 60 segundos y al cerrar el servidor
- **Atajos de Teclado**: Controles rápidos para una experiencia de usuario fluida
- **Responsive**: Funciona en computadoras de escritorio, tablets y dispositivos móviles

## 🛠️ Stack Tecnológico

- **Backend**: Python 3.9+ con FastAPI
- **Servidor ASGI**: Uvicorn
- **Comunicación en Tiempo Real**: WebSockets
- **Frontend**: HTML5 Canvas, CSS3, JavaScript (Vanilla)
- **Persistencia**: Almacenamiento en memoria con serialización a JSON

## 📋 Requisitos Previos

- Python 3.10 o superior
- pip (gestor de paquetes de Python)

## 🚀 Instalación y Ejecución

### 1. Clonar o Descargar el Proyecto

```bash
cd collaborative-drawing-app
```

### 2. Crear un Entorno Virtual

**En Linux/macOS:**
```bash
python3.10 -m venv venv
source venv/bin/activate
```

**En Windows:**
```bash
python -m venv venv
.\venv\Scripts\activate
```

*Nota: En Linux, puede que necesites instalar `python3.10-venv` primero: `sudo apt install python3.10-venv`*

### 3. Instalar Dependencias

```bash
pip install -r backend/requirements.txt
```

### 4. Ejecutar el Servidor

Desde el directorio raíz del proyecto:

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

El flag `--reload` es opcional y permite que el servidor se reinicie automáticamente al detectar cambios en el código (útil para desarrollo).

### 5. Acceder a la Aplicación

Abre tu navegador y visita:

- **Página de inicio**: `http://localhost:8000/`
- **Sala de dibujo específica**: `http://localhost:8000/drawing/nombre-del-dibujo`

Comparte la URL con otros usuarios para colaborar en tiempo real.

## 🎮 Cómo Usar

### Modos de Operación

La aplicación tiene dos modos principales:

#### **Modo Capas** (Layer Mode)
En este modo puedes crear y editar capas poligonales:

1. **Crear una Nueva Capa**:
   - Haz clic en el botón `+` amarillo
   - Haz clic en el canvas para agregar nodos al polígono
   - Arrastra los nodos para moverlos
   - Presiona Enter o el botón ✓ para finalizar

2. **Seleccionar una Capa**:
   - Haz clic dentro de cualquier polígono para seleccionarlo
   - O usa las teclas numéricas 1-9

3. **Editar Nodos**:
   - Arrastra los nodos de una capa seleccionada para modificar su forma
   - Usa el botón X para eliminar el último nodo

#### **Modo Dibujo** (Draw Mode)
En este modo puedes dibujar dentro de las capas:

1. Selecciona una capa primero (en modo capas)
2. Cambia a modo dibujo
3. Elige el tamaño del pincel
4. Selecciona un color o usa el borrador
5. Dibuja dentro de la capa seleccionada

### Atajos de Teclado

#### Generales
- `L` - Cambiar a modo Capas
- `D` - Cambiar a modo Dibujo
- `ESC` - Cancelar operación actual

#### Modo Capas
- `N` - Nueva capa
- `1-9` - Seleccionar capa por número
- `Q,W,E,R,T,Y,U,I,O,P` - Alternar visibilidad de capas
- `Enter` - Finalizar polígono
- `Delete/Backspace` - Eliminar último nodo

#### Modo Dibujo
- `E` - Alternar borrador
- `[` - Disminuir tamaño del pincel
- `]` - Aumentar tamaño del pincel

### Panel de Herramientas

El panel superior contiene:

- **Botones de Modo**: Alterna entre modo Capas y modo Dibujo
- **Herramientas de Capa**: Crear, editar y finalizar polígonos
- **Tamaños de Pincel**: 4 tamaños predefinidos
- **Paleta de Colores**: 8 colores predefinidos + botón para agregar colores personalizados
- **Borrador**: Para borrar trazos dentro de una capa
- **Lista de Capas**: Vista rápida de todas las capas

## 📁 Estructura del Proyecto

```
collaborative-drawing-app/
│
├── backend/
│   ├── main.py              # Servidor FastAPI principal
│   ├── drawings_db.py       # Base de datos en memoria
│   ├── persistence.py       # Guardado/carga de archivos
│   └── requirements.txt     # Dependencias de Python
│
├── frontend/
│   ├── index.html          # Estructura HTML
│   └── static/
│       ├── css/
│       │   └── style.css   # Estilos CSS
│       └── js/
│           ├── main.js     # Punto de entrada de la aplicación
│           ├── canvas.js   # Lógica del canvas y capas
│           ├── websocket.js # Cliente WebSocket
│           └── ui.js       # Gestión de la interfaz
│
├── drawing_data/           # Dibujos guardados (se crea automáticamente)
└── README.md
```

## 💾 Persistencia de Datos

Los dibujos se guardan automáticamente:

- **Cada 60 segundos** mientras el servidor está en ejecución
- **Al cerrar el servidor** (graceful shutdown)
- Los archivos se guardan en el directorio `drawing_data/` como archivos JSON

## 🌐 Colaboración en Tiempo Real

Cada sala de dibujo (identificada por su nombre en la URL) mantiene su propio estado. Todos los usuarios conectados a la misma URL verán y podrán editar el mismo dibujo en tiempo real. Los cambios se sincronizan instantáneamente a través de WebSockets.

## 🔧 Configuración Avanzada

### Cambiar el Puerto

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 3000
```

### Ejecutar en Modo Producción

Para producción, omite el flag `--reload`:

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

### Configurar Guardado Automático

Para cambiar el intervalo de guardado automático, edita `backend/main.py`:

```python
async def periodic_save_task():
    while True:
        await asyncio.sleep(60)  # Cambia este valor (en segundos)
        # ...
```

## 🧪 Testing

Este proyecto incluye pruebas completas para backend y frontend.

### Ejecutar Tests del Backend

```bash
# Instalar dependencias de testing
pip install -r backend/requirements.txt

# Ejecutar todos los tests
pytest backend/tests/ -v

# Ejecutar con cobertura
pytest backend/tests/ --cov=backend --cov-report=html
```

### Ejecutar Tests del Frontend

Abre `frontend/tests/test_runner.html` en tu navegador y haz clic en "Run All Tests".

### Cobertura de Tests

- **Backend**: ~90% de cobertura
  - `drawings_db.py`: 100%
  - `persistence.py`: 95%
  - `main.py`: 85%
- **Frontend**: Tests unitarios para funciones críticas

Para más detalles, consulta [TESTING.md](TESTING.md).

## 🐛 Solución de Problemas

### El servidor no inicia

- Verifica que Python 3.10+ esté instalado: `python --version`
- Asegúrate de que el entorno virtual esté activado
- Verifica que todas las dependencias estén instaladas: `pip list`

### Error de conexión WebSocket

- Verifica que el servidor esté en ejecución
- Comprueba que no haya firewalls bloqueando el puerto 8000
- Revisa la consola del navegador para más detalles

### Los dibujos no se guardan

- Verifica que el directorio `drawing_data/` tenga permisos de escritura
- Revisa los logs del servidor para mensajes de error

### Los tests fallan

- Asegúrate de estar en el directorio raíz del proyecto
- Verifica que todas las dependencias de testing estén instaladas
- Consulta [TESTING.md](TESTING.md) para más información

## 🤝 Contribuciones

Este proyecto fue creado como una aplicación de demostración. Siéntete libre de modificarlo y mejorarlo según tus necesidades.

## 📄 Licencia

Este proyecto es de código abierto y está disponible para uso educativo y comercial.

## 👥 Créditos

Desarrollado siguiendo las especificaciones de una aplicación de dibujo colaborativo con capas poligonales.

---

¡Disfruta dibujando en colaboración! 🎨✨

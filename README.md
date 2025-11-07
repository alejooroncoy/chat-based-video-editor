# Editor de Video Basado en Chat

Editor de video basado en chat que permite editar videos mediante comandos en lenguaje natural. Construido con FastAPI, LangChain, LangGraph, React, TypeScript, FFmpeg y MinIO, siguiendo principios SOLID y patrones de diseño.

## Características

- 🎬 Subir videos y procesarlos
- 💬 Editar videos mediante comandos en lenguaje natural
- 📝 Agregar y modificar subtítulos
- 🎨 Cambiar estilo, tamaño y color de fuente de subtítulos
- ⚡ Procesamiento en tiempo real
- 🏗️ Arquitectura limpia con principios SOLID

## Arquitectura

El proyecto sigue una arquitectura en capas:

- **Domain**: Entidades y lógica de negocio pura
- **Application**: Casos de uso, servicios y patrones de diseño
- **Infrastructure**: Implementaciones concretas (API, LLM, Storage, Video)

### Patrones de Diseño Implementados

- **Strategy Pattern**: Para diferentes tipos de ediciones
- **Factory Pattern**: Para crear instancias de editores, LLM y storage
- **Repository Pattern**: Para abstracción de almacenamiento
- **Chain of Responsibility**: Para procesar comandos en cadena

## Requisitos

- Python 3.9+
- Node.js 16+
- FFmpeg instalado en el sistema
- MinIO (o acceso a S3-compatible storage)
- API Key de Google Gemini

## Instalación

### Backend

1. Navegar al directorio del backend:
```bash
cd backend
```

2. Crear entorno virtual:
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. Instalar dependencias:
```bash
pip install -r requirements.txt
```

4. Configurar variables de entorno:
```bash
cp .env.example .env
# Editar .env con tus credenciales
```

5. Iniciar MinIO (usando Docker):
```bash
docker run -p 9000:9000 -p 9001:9001 \
  -e "MINIO_ROOT_USER=minioadmin" \
  -e "MINIO_ROOT_PASSWORD=minioadmin" \
  minio/minio server /data --console-address ":9001"
```

6. Iniciar el servidor:
```bash
python main.py
```

### Frontend

1. Navegar al directorio del frontend:
```bash
cd frontend
```

2. Instalar dependencias:
```bash
npm install
```

3. Configurar variables de entorno:
```bash
cp .env.example .env
# Editar .env si es necesario
```

4. Iniciar el servidor de desarrollo:
```bash
npm start
```

## Configuración

### Variables de Entorno del Backend

- `GEMINI_API_KEY`: API key de Google Gemini
- `MINIO_ENDPOINT`: Endpoint de MinIO (default: localhost:9000)
- `MINIO_ACCESS_KEY`: Access key de MinIO
- `MINIO_SECRET_KEY`: Secret key de MinIO
- `MINIO_BUCKET_NAME`: Nombre del bucket (default: videos)
- `FFMPEG_PATH`: Ruta al ejecutable de FFmpeg (default: ffmpeg)

### Variables de Entorno del Frontend

- `REACT_APP_API_URL`: URL del API backend (default: http://localhost:8000/api/v1)

## Uso

1. Inicia el backend y frontend según las instrucciones de instalación
2. Abre el navegador en `http://localhost:3000`
3. Sube un video usando el componente de upload
4. Envía comandos en lenguaje natural para editar el video:
   - "Agrega subtítulos que digan 'Hola mundo' del segundo 0 al 5"
   - "Cambia el color de los subtítulos a rojo"
   - "Aumenta el tamaño de fuente a 32"
   - "Cambia el estilo de fuente a bold"

## Estructura del Proyecto

```
chat-based-video-editor/
├── backend/
│   ├── app/
│   │   ├── domain/          # Entidades e interfaces
│   │   ├── application/     # Casos de uso y servicios
│   │   ├── infrastructure/   # Implementaciones
│   │   └── core/             # Configuración
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/       # Componentes React
│   │   ├── services/         # Servicios API
│   │   └── types/            # Tipos TypeScript
│   └── package.json
└── README.md
```

## Tecnologías

- **Backend**: FastAPI, LangChain, LangGraph, FFmpeg, MinIO
- **Frontend**: React, TypeScript, Axios
- **LLM**: Google Gemini
- **Storage**: MinIO (S3-compatible)

## Principios SOLID

El proyecto sigue los principios SOLID:

- **Single Responsibility**: Cada clase tiene una única responsabilidad
- **Open/Closed**: Extensible sin modificar código existente
- **Liskov Substitution**: Implementaciones intercambiables
- **Interface Segregation**: Interfaces específicas y pequeñas
- **Dependency Inversion**: Dependencias hacia abstracciones

## Licencia

MIT


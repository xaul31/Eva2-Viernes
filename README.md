# CiberDuo

CiberDuo es una aplicación web educativa desarrollada con Django para
presentar cuestionarios de ciberseguridad organizados por perfiles.

## Funcionalidades

- Registro e inicio de sesión de usuarios.
- Dashboard con los perfiles disponibles.
- Preguntas organizadas por perfil.
- Respuestas de selección múltiple con retroalimentación.
- Historial de respuestas del usuario.
- Panel de administración para gestionar:
  - Perfiles.
  - Preguntas.
  - Opciones de respuesta.
  - Tipos de amenaza.
  - Medios.
- Control de intentos fallidos de inicio de sesión mediante Django Axes.
- Consentimiento de cookies.
- Preferencia de modo claro u oscuro guardada en cookies.

## Tecnologías

- Python 3.10 o superior.
- Django 4.2.30.
- MySQL.
- Bootstrap 5.
- Django Axes.

## Requisitos previos

Antes de ejecutar el proyecto debes tener instalado:

- Python.
- MySQL Server.
- Las herramientas necesarias para compilar `mysqlclient` en tu sistema.

También debes crear una base de datos llamada `ciberduo` en MySQL:

```sql
CREATE DATABASE ciberduo;
```

## Instalación

1. Clona o descarga el proyecto.

2. Entra en la carpeta principal:

```bash
cd Eva2-Viernes
```

3. Crea y activa un entorno virtual:

```bash
python -m venv venv
```

En Windows:

```bash
venv\Scripts\activate
```

En macOS o Linux:

```bash
source venv/bin/activate
```

4. Instala las dependencias:

```bash
pip install -r requirements.txt
```

5. Configura la conexión a MySQL en `CiberDuo/settings.py` si tus datos
   de usuario, contraseña, host o puerto son diferentes.

6. Ejecuta las migraciones:

```bash
python manage.py migrate
```

7. Crea un usuario administrador:

```bash
python manage.py createsuperuser
```

8. Inicia el servidor:

```bash
python manage.py runserver
```

La aplicación estará disponible en:

```text
http://127.0.0.1:8000/
```

## Uso de la aplicación

1. Accede al formulario de inicio de sesión.
2. Después de iniciar sesión, selecciona un perfil desde el dashboard.
3. Responde las preguntas asociadas al perfil.
4. Consulta tus resultados desde **Mi historial**.

Los usuarios administradores pueden acceder al panel de administración
desde el enlace disponible en el dashboard.

## API REST

La API utiliza Django REST Framework y se publica bajo `/api/v1/`. Requiere
una sesión Django autenticada, igual que las vistas actuales del cuestionario.
Las operaciones de escritura del panel API están restringidas a usuarios staff.

| Método | Ruta | Acceso | Función |
| --- | --- | --- | --- |
| GET | `/api/v1/perfiles/` | Usuario autenticado | Lista perfiles activos. |
| GET | `/api/v1/perfiles/<slug>/preguntas/` | Usuario autenticado | Lista preguntas válidas del perfil y sus opciones. |
| POST | `/api/v1/preguntas/<id>/responder/` | Usuario autenticado | Registra una respuesta y devuelve su resultado. |
| GET | `/api/v1/historial/` | Usuario autenticado | Lista solo las respuestas del usuario actual. |
| GET, POST, PUT, PATCH, DELETE | `/api/v1/admin/<recurso>/` y `/api/v1/admin/<recurso>/<id>/` | Staff | Gestiona `perfiles`, `amenazas`, `medios`, `preguntas` y `opciones`. |

Para responder, envía JSON con el identificador de una opción, por ejemplo:

```json
{"opcion": 12}
```

La API no incluye la respuesta correcta ni la retroalimentación al consultar las
preguntas. La respuesta y su retroalimentación se devuelven al enviar la opción.
Las respuestas enviadas desde la web conservan su comportamiento actual y no se
guardan automáticamente en el historial. Las solicitudes de escritura usando
sesión Django deben incluir el token CSRF.

### Analizador de URLs con VirusTotal

El analizador está disponible para usuarios autenticados desde **Analizar URL
con VirusTotal** en el dashboard (`/analizador/virustotal/`). También puedes
usar la API REST:

1. Envía `POST /api/v1/analizador/` con JSON `{"url":"https://ejemplo.com"}`.
   La respuesta `202 Accepted` incluye `analysis_id` mientras VirusTotal procesa
   la URL.
2. Consulta `GET /api/v1/analizador/<analysis_id>/` hasta que `estado` sea
   `completed`; la respuesta incluye estadísticas y resultados de los motores.

Ambos endpoints requieren una sesión Django autenticada. Las solicitudes POST
con sesión deben incluir el token CSRF. Configura `VIRUSTOTAL_API_KEY` en el
archivo `.env`; la clave se usa únicamente desde el backend.

## Estructura principal

```text
Eva2-Viernes/
├── CiberDuo/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── contenido/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   ├── static/contenido/estilos.css
│   └── templates/contenido/
├── manage.py
├── requirements.txt
└── README.md
```

## Comandos útiles

Comprobar la configuración de Django:

```bash
python manage.py check
```

Crear nuevas migraciones:

```bash
python manage.py makemigrations
```

Aplicar migraciones:

```bash
python manage.py migrate
```

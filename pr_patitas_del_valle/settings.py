
# Permite construir rutas de archivos y carpetas.
import os
from pathlib import Path
from django.contrib.messages import constants as mensajes

# Permite leer la cadena de conexión de la base de datos.
import dj_database_url


# Obtiene la ruta absoluta de la carpeta principal del proyecto.
BASE_DIR = Path(__file__).resolve().parent.parent


# Lee la clave secreta desde el entorno del servidor.
# Si no existe, utiliza esta clave únicamente en desarrollo local.
SECRET_KEY = os.environ.get(
    "SECRET_KEY",
    "django-insecure-patitas-desarrollo-local-no-usar-en-produccion-2026"
)


# En el computador se utiliza DEBUG=True.
# En Render se establecerá DEBUG=False mediante una variable de entorno.
DEBUG = os.environ.get("DEBUG", "True") == "True"

# Evita arrancar en producción si no se configuró una clave secreta.
if not DEBUG and "SECRET_KEY" not in os.environ:
    raise RuntimeError(
        "Falta la variable de entorno SECRET_KEY en el servidor."
    )

# Lista de dominios autorizados para acceder al proyecto.
ALLOWED_HOSTS = []

# Render proporciona automáticamente el dominio del servicio.
RENDER_EXTERNAL_HOSTNAME = os.environ.get("RENDER_EXTERNAL_HOSTNAME")

if RENDER_EXTERNAL_HOSTNAME:
    # Permite que Django acepte las solicitudes del dominio publicado.
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)

    # Autoriza las solicitudes HTTPS procedentes del dominio de Render.
    CSRF_TRUSTED_ORIGINS = [
        f"https://{RENDER_EXTERNAL_HOSTNAME}"
    ]

    # Indica a Django que Render recibe HTTPS aunque internamente
    # el servidor de aplicación pueda comunicarse mediante HTTP.
    SECURE_PROXY_SSL_HEADER = (
        "HTTP_X_FORWARDED_PROTO",
        "https"
    )

    # Protege las cookies de sesión y CSRF mediante HTTPS.
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True


# =========================================
# APLICACIONES INSTALADAS
# =========================================

INSTALLED_APPS = [

    # Personalización visual del panel administrativo.
    'jazzmin',

    # Aplicaciones internas de Django.
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Aplicaciones propias de Patitas del Valle.
    'app_agenda',
    'app_catalogo',
    'app_pedidos',
    'app_usuarios',
]


# =========================================
# MIDDLEWARE
# =========================================

MIDDLEWARE = [

    # Proporciona seguridad básica en las solicitudes.
    'django.middleware.security.SecurityMiddleware',

    # Permite que Django sirva los archivos estáticos (CSS, JS, imágenes) directamente en producción
    "whitenoise.middleware.WhiteNoiseMiddleware",

    # Administra las sesiones de los usuarios.
    'django.contrib.sessions.middleware.SessionMiddleware',

    # Procesa las URL de las solicitudes.
    'django.middleware.common.CommonMiddleware',

    # Protege los formularios contra ataques CSRF.
    'django.middleware.csrf.CsrfViewMiddleware',

    # Identifica al usuario que inició sesión.
    'django.contrib.auth.middleware.AuthenticationMiddleware',

    # Permite mostrar mensajes de éxito, error e información.
    'django.contrib.messages.middleware.MessageMiddleware',

    # Protege contra determinados ataques mediante marcos HTML.
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


# Indica dónde se encuentra la configuración principal de URL.
ROOT_URLCONF = 'pr_patitas_del_valle.urls'


# =========================================
# CONFIGURACIÓN DE PLANTILLAS
# =========================================

TEMPLATES = [

    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',

        # Indica que las plantillas generales están en la carpeta templates.
        'DIRS': [BASE_DIR / 'templates'],

        # También permite buscar plantillas dentro de las aplicaciones.
        'APP_DIRS': True,

        'OPTIONS': {

            # Facilita el acceso a información de la solicitud,
            # usuario, mensajes y cantidad de productos del carrito.
            'context_processors': [

                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',

                # Proporciona la información del carrito a las plantillas.
                'app_pedidos.context_processors.datos_carrito',
            ],
        },
    },
]


# Configuración de la aplicación WSGI.
WSGI_APPLICATION = 'pr_patitas_del_valle.wsgi.application'


# =========================================
# BASE DE DATOS
# =========================================

# Si existe DATABASE_URL, Django utilizará la base PostgreSQL de Neon.
# Si no existe, continuará utilizando SQLite en el computador.
DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=300,
        conn_health_checks=True,
    )
}


# =========================================
# VALIDACIÓN DE CONTRASEÑAS
# =========================================

AUTH_PASSWORD_VALIDATORS = [

    # Evita contraseñas demasiado similares a los datos del usuario.
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },

    # Exige una longitud mínima de contraseña.
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },

    # Evita contraseñas comunes.
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },

    # Impide utilizar contraseñas compuestas únicamente por números.
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# =========================================
# IDIOMA, FECHA Y HORA
# =========================================

# Define el idioma español de Colombia.
LANGUAGE_CODE = 'es-co'

# Establece la zona horaria de Colombia.
TIME_ZONE = 'America/Bogota'

# Activa la internacionalización.
USE_I18N = True

# Permite manejar fechas con información de zona horaria.
USE_TZ = True


# =========================================
# ARCHIVOS ESTÁTICOS Y MULTIMEDIA
# =========================================

# URL desde la que se entregan los archivos estáticos.
STATIC_URL = "/static/"

# Carpeta que contiene nuestros archivos propios:
# CSS, logos y otros recursos del diseño.
STATICFILES_DIRS = [
    BASE_DIR / "static"
]

# Configuración de imágenes y archivos que suben los usuarios.
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# Configuración que solamente se activa en producción.
if not DEBUG:

    # Carpeta donde collectstatic reúne los archivos estáticos.
    STATIC_ROOT = BASE_DIR / "staticfiles"

    # Configuración de almacenamiento de archivos.
    # WhiteNoise se encarga de entregar los archivos estáticos.
    STORAGES = {
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage"
        },
        "staticfiles": {
            "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"
        },
    }


# =========================================
# CONFIGURACIÓN GENERAL DE DJANGO
# =========================================

# Tipo de identificador automático utilizado por los modelos.
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Utiliza separadores de miles en los números mostrados.
USE_THOUSAND_SEPARATOR = True


# =========================================
# PERSONALIZACIÓN DEL PANEL JAZZMIN
# =========================================

JAZZMIN_SETTINGS = {

    # Título de la pestaña del administrador.
    "site_title": "Patitas del Valle",

    # Encabezado del panel administrativo.
    "site_header": "Patitas del Valle",

    # Nombre de la tienda en la barra lateral.
    "site_brand": "Patitas del Valle",

    # Mensaje de bienvenida del panel.
    "welcome_sign": "Panel de gestión de la tienda",

    # Texto del pie de página.
    "copyright": "Patitas del Valle · Cali",

    # Permite personalizar la interfaz de Jazzmin.
    "show_ui_builder": True,

    # Mantiene desplegados los grupos del menú lateral.
    "navigation_expanded": True,
}


# =========================================
# MENSAJES DE DJANGO
# =========================================

# Asocia los mensajes de error con la clase danger de Bootstrap.
MESSAGE_TAGS = {
    mensajes.ERROR: "danger",
}


# =========================================
# AUTENTICACIÓN
# =========================================

# Dirección del formulario de inicio de sesión.
LOGIN_URL = "/usuarios/login/"

# Duración de la sesión: siete días expresados en segundos.
SESSION_COOKIE_AGE = 60 * 60 * 24 * 7


# =========================================
# RECUPERACIÓN DE CONTRASEÑA
# =========================================

# Durante el desarrollo, muestra los correos de recuperación
# directamente en la terminal donde se ejecuta runserver.
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

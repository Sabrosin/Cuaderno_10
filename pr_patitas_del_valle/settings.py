
import os
from pathlib import Path

from django.contrib.messages import constants as mensajes


# Obtiene la ruta absoluta de la carpeta principal del proyecto.
BASE_DIR = Path(__file__).resolve().parent.parent


# Lee la clave secreta desde una variable de entorno.
# El valor alternativo es únicamente para desarrollo local.
SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-clave-temporal-solo-desarrollo"
)


# Activa el modo de desarrollo para mostrar errores y servir archivos estáticos.
DEBUG = True


# Permite ejecutar el proyecto en el computador local.
ALLOWED_HOSTS = []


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

DATABASES = {

    'default': {

        # Utiliza SQLite como motor de base de datos.
        'ENGINE': 'django.db.backends.sqlite3',

        # Ubicación del archivo de base de datos.
        'NAME': BASE_DIR / 'db.sqlite3',
    },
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
# ARCHIVOS ESTÁTICOS
# =========================================

# Dirección desde la cual el navegador solicita los archivos estáticos.
STATIC_URL = '/static/'

# Carpeta donde se encuentran CSS, JavaScript e imágenes propias.
STATICFILES_DIRS = [
    BASE_DIR / 'static',
]

# Carpeta de destino para recopilar los archivos estáticos en producción.
STATIC_ROOT = BASE_DIR / 'staticfiles'


# =========================================
# ARCHIVOS MULTIMEDIA
# =========================================

# Dirección utilizada para acceder a imágenes y otros archivos multimedia.
MEDIA_URL = '/media/'

# Carpeta donde se guardan los archivos subidos por los usuarios.
MEDIA_ROOT = BASE_DIR / 'media'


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


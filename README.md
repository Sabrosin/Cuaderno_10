
# Patitas del Valle – Tienda y agenda para mascotas (Cali)

Proyecto integrador del curso de Django del SENA – ADSO.

## Descripción

Patitas del Valle es una aplicación web desarrollada con Django para administrar una tienda de productos y servicios para mascotas.

Incluye:
- Registro e inicio de sesión de usuarios.
- Administración de perfiles y mascotas.
- Catálogo de productos y servicios.
- Carrito de compras y gestión de pedidos.
- Agendamiento y cancelación de citas.
- Control de inventario.
- Panel administrativo personalizado.
- Recuperación de contraseñas.
- Validaciones y páginas de error personalizadas.

## Requisitos

- Python 3.13 o compatible.
- pip.
- Git (opcional, para clonar el proyecto).

## Instalación

1. Crear el entorno virtual:

   `python -m venv venv`

2. Activar el entorno virtual en Windows:

   `venv\Scripts\activate`

3. Instalar las dependencias:

   `pip install -r requirements.txt`

4. Aplicar las migraciones:

   `python manage.py migrate`

5. Crear el administrador:

   `python manage.py createsuperuser`

6. Iniciar el servidor:

   `python manage.py runserver`

Abrir en el navegador: http://127.0.0.1:8000/

## Datos de ejemplo

Ingresar al panel administrativo con un usuario administrador y utilizar la opción «Cargar datos de ejemplo», si está disponible en el menú.

También se pueden registrar usuarios cliente desde la aplicación.

## Pruebas

Ejecutar las pruebas con Django:

`python manage.py test`

También se pueden ejecutar con Pytest:

`python -m pytest`

## Usuarios de prueba

- Cliente: crear una cuenta mediante el formulario de registro.
- Administrador: crear una cuenta mediante `python manage.py createsuperuser`.

No se incluyen contraseñas reales en este repositorio.

## Tecnologías

- Python
- Django
- SQLite para desarrollo local
- Bootstrap
- Jazzmin
- Pytest
- pytest-django

## Autor

[Nombre del aprendiz] – [Número de ficha]

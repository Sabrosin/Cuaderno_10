# Importa Group para consultar los grupos de usuarios.
# Importa User para crear los usuarios que participan en las pruebas.
from django.contrib.auth.models import Group, User

# TestCase permite crear y ejecutar las pruebas con Django.
from django.test import TestCase

# reverse permite obtener las URL utilizando sus nombres definidos en urls.py.
from django.urls import reverse

# Importa Perfil para comprobar que el registro cree los datos adicionales.
from .models import Perfil

# Importa las constantes con los nombres de los roles,
# la función para crear los grupos y la función que identifica administradores.
from .permisos import (
    ROL_ADMINISTRADOR,
    ROL_CLIENTE,
    crear_roles,
    es_administrador,
)


# Diccionario con los datos válidos que se utilizarán
# en las pruebas relacionadas con el registro.
# Se reutiliza para evitar escribir todos los datos en cada prueba.
DATOS_VALIDOS = {
    "first_name": "Laura",
    "last_name": "Gomez",
    "username": "laura",
    "email": "laura@correo.example",
    "telefono": "3001234567",
    "barrio": "San Fernando",
    "direccion": "Calle 5",
    "password": "ClaveSegura#2026",
    "password2": "ClaveSegura#2026",
}


# Agrupa las pruebas relacionadas con la creación de usuarios y perfiles.
class RegistroTests(TestCase):

    # PRUEBA 1:
    # Comprueba que un registro válido cree correctamente
    # el usuario, su perfil y su rol de cliente,
    # y que la sesión quede iniciada.
    def test_registro_valido_crea_usuario_perfil_rol_y_sesion(self):

        # Envía los datos al formulario de registro como si una persona
        # estuviera completándolo desde el navegador.
        respuesta = self.client.post(
            reverse("registro"),
            DATOS_VALIDOS
        )

        # Comprueba que después del registro exitoso
        # el sistema redirija a la página de inicio.
        self.assertRedirects(respuesta, reverse("inicio"))

        # Busca el usuario que debe haberse creado con esos datos.
        usuario = User.objects.get(username="laura")

        # Comprueba que exista un perfil relacionado con el usuario
        # y que el barrio se haya guardado correctamente.
        self.assertTrue(
            Perfil.objects.filter(
                usuario=usuario,
                barrio="San Fernando"
            ).exists()
        )

        # Comprueba que al usuario se le haya asignado
        # automáticamente el grupo o rol de cliente.
        self.assertTrue(
            usuario.groups.filter(name=ROL_CLIENTE).exists()
        )

        # Comprueba que el registro haya dejado la sesión iniciada.
        # Si puede acceder a la página protegida del perfil con estado 200,
        # significa que el acceso fue permitido.
        self.assertEqual(
            self.client.get(reverse("perfil")).status_code,
            200
        )

    # PRUEBA 2:
    # Comprueba que el sistema rechace el registro
    # cuando las dos contraseñas ingresadas sean diferentes.
    def test_contrasenas_distintas_no_crean_usuario(self):

        # Copia los datos válidos utilizando **.
        # Después reemplaza password2 por una contraseña diferente.
        # Los demás campos conservan sus valores originales.
        datos = {
            **DATOS_VALIDOS,
            "password2": "otra-clave"
        }

        # Envía el formulario con las contraseñas diferentes.
        respuesta = self.client.post(reverse("registro"), datos)

        # Comprueba que el sistema vuelva a mostrar el formulario.
        self.assertEqual(respuesta.status_code, 200)

        # Comprueba que aparezca el mensaje de contraseñas diferentes.
        self.assertContains(
            respuesta,
            "Las contraseñas no coinciden."
        )

        # Comprueba que el usuario no haya sido creado.
        self.assertFalse(
            User.objects.filter(username="laura").exists()
        )

    # PRUEBA 3:
    # Comprueba que no se pueda registrar un nombre de usuario
    # que ya esté utilizado por otra persona.
    def test_usuario_duplicado_es_rechazado(self):

        # Crea previamente un usuario llamado laura.
        User.objects.create_user(
            "laura",
            "otro@correo.example",
            "ClaveSegura#2026"
        )

        # Intenta registrar nuevamente el nombre de usuario laura.
        respuesta = self.client.post(
            reverse("registro"),
            DATOS_VALIDOS
        )

        # Comprueba que el sistema informe que el nombre ya está ocupado.
        self.assertContains(
            respuesta,
            "Ese nombre de usuario ya está en uso."
        )

        # Comprueba que solamente exista un usuario con ese nombre.
        self.assertEqual(
            User.objects.filter(username="laura").count(),
            1
        )

    # PRUEBA 4:
    # Comprueba que se rechace un correo electrónico
    # que no cumple el formato requerido por el proyecto.
    def test_correo_invalido_es_rechazado(self):

        # Copia los datos válidos, pero reemplaza el correo
        # por un texto que no contiene un formato de correo válido.
        datos = {
            **DATOS_VALIDOS,
            "email": "sin-arroba"
        }

        # Envía el formulario con el correo inválido.
        respuesta = self.client.post(reverse("registro"), datos)

        # Comprueba que aparezca el mensaje de correo inválido.
        self.assertContains(
            respuesta,
            "El correo electrónico no es válido."
        )

        # Comprueba que el registro haya sido rechazado
        # y que el usuario no exista en la base de datos.
        self.assertFalse(
            User.objects.filter(username="laura").exists()
        )

    # PRUEBA 5:
    # Comprueba que el número de teléfono tenga exactamente
    # diez dígitos, según la validación del proyecto.
    def test_telefono_debe_tener_diez_digitos(self):

        # Copia los datos válidos, pero reemplaza el teléfono
        # por uno que solamente tiene ocho dígitos.
        datos = {
            **DATOS_VALIDOS,
            "telefono": "30012345"
        }

        # Envía el formulario con el teléfono incorrecto.
        respuesta = self.client.post(reverse("registro"), datos)

        # Comprueba que aparezca el mensaje de validación correspondiente.
        self.assertContains(
            respuesta,
            "El teléfono debe contener exactamente 10 dígitos."
        )

        # Comprueba que el usuario no se haya registrado.
        self.assertFalse(
            User.objects.filter(username="laura").exists()
        )


# Agrupa las pruebas de inicio y cierre de sesión.
class SesionTests(TestCase):

    # Prepara un usuario antes de ejecutar cada prueba de esta clase.
    def setUp(self):

        # Crea un usuario llamado Carlos para utilizarlo
        # en los diferentes escenarios de autenticación.
        self.usuario = User.objects.create_user(
            "carlos",
            "carlos@correo.example",
            "ClaveSegura#2026"
        )

    # PRUEBA 6:
    # Comprueba que un usuario pueda iniciar sesión
    # utilizando sus credenciales correctas.
    def test_login_correcto(self):

        # Envía el nombre de usuario y la contraseña correctos.
        respuesta = self.client.post(
            reverse("login"),
            {
                "username": "carlos",
                "password": "ClaveSegura#2026"
            }
        )

        # Comprueba que el sistema redirija al usuario a la página de inicio.
        self.assertRedirects(respuesta, reverse("inicio"))

    # PRUEBA 7:
    # Comprueba que el sistema muestre un error
    # cuando se intenta iniciar sesión con una contraseña incorrecta.
    def test_login_incorrecto_muestra_error(self):

        # Envía el usuario correcto, pero una contraseña incorrecta.
        respuesta = self.client.post(
            reverse("login"),
            {
                "username": "carlos",
                "password": "incorrecta"
            }
        )

        # Comprueba que el mensaje de error aparezca en la respuesta.
        self.assertContains(
            respuesta,
            "Usuario o contraseña incorrectos."
        )

    # PRUEBA 8:
    # Comprueba que un visitante sin sesión no pueda acceder
    # a una página protegida como el perfil.
    def test_pagina_protegida_redirige_al_login(self):

        # Un visitante anónimo intenta consultar el perfil.
        respuesta = self.client.get(reverse("perfil"))

        # Comprueba que se produzca una redirección.
        self.assertEqual(respuesta.status_code, 302)

        # Comprueba que la URL de respuesta contenga el login.
        self.assertIn(reverse("login"), respuesta.url)

    # PRUEBA 9:
    # Comprueba que después de iniciar sesión el sistema
    # pueda devolver al usuario a la página que había solicitado.
    def test_login_vuelve_a_la_pagina_solicitada(self):

        # Obtiene la dirección de la página de perfil.
        destino = reverse("perfil")

        # Envía las credenciales correctas y el destino al que desea volver.
        respuesta = self.client.post(
            reverse("login"),
            {
                "username": "carlos",
                "password": "ClaveSegura#2026",
                "next": destino
            }
        )

        # Comprueba que después del login se redirija al perfil.
        self.assertRedirects(respuesta, destino)

    # PRUEBA 10:
    # Comprueba que el sistema no permita utilizar el parámetro next
    # para redirigir al usuario hacia una página externa no autorizada.
    def test_login_no_redirige_a_sitios_externos(self):

        # Intenta iniciar sesión con credenciales correctas,
        # pero manipula el parámetro next para indicar un sitio externo.
        respuesta = self.client.post(
            reverse("login"),
            {
                "username": "carlos",
                "password": "ClaveSegura#2026",
                "next": "https://sitio-malicioso.example/"
            }
        )

        # Comprueba que el sistema ignore ese destino externo
        # y redirija al usuario a la página de inicio.
        self.assertRedirects(respuesta, reverse("inicio"))

    # PRUEBA 11:
    # Comprueba que cerrar sesión solamente acepte POST
    # y que, después de cerrar sesión, el usuario pierda el acceso
    # a las páginas protegidas.
    def test_logout_solo_acepta_post(self):

        # Inicia sesión directamente con el usuario de prueba.
        # Esto permite probar el cierre de sesión sin llenar el login.
        self.client.force_login(self.usuario)

        # Intenta cerrar sesión utilizando GET.
        # Este método no debe estar permitido para esa acción.
        self.assertEqual(
            self.client.get(reverse("logout")).status_code,
            405
        )

        # Envía una solicitud POST para cerrar sesión correctamente.
        respuesta = self.client.post(reverse("logout"))

        # Comprueba que el sistema redirija a la página de inicio.
        self.assertRedirects(respuesta, reverse("inicio"))

        # Intenta consultar el perfil después del cierre de sesión.
        # Debe ser redirigido porque ya no tiene una sesión activa.
        self.assertEqual(
            self.client.get(reverse("perfil")).status_code,
            302
        )


# Agrupa las pruebas relacionadas con los roles y los permisos.
class RolesTests(TestCase):

    # Prepara los grupos y usuarios que utilizarán estas pruebas.
    def setUp(self):

        # Ejecuta la función que obtiene o crea los grupos del proyecto.
        # Devuelve el grupo Cliente y el grupo Administrador.
        self.cliente_rol, self.admin_rol = crear_roles()

        # Crea un usuario normal llamado cliente.
        self.cliente = User.objects.create_user(
            "cliente",
            "cliente@correo.example",
            "ClaveSegura#2026"
        )

        # Asigna al usuario el grupo Cliente.
        self.cliente.groups.add(self.cliente_rol)

        # Crea un usuario administrador con acceso al panel.
        # is_staff=True permite el acceso al sitio administrativo de Django.
        self.admin = User.objects.create_user(
            "admin1",
            "admin@correo.example",
            "ClaveSegura#2026",
            is_staff=True
        )

        # Asigna al administrador el grupo correspondiente.
        self.admin.groups.add(self.admin_rol)

    # PRUEBA 12:
    # Comprueba que ejecutar la función crear_roles varias veces
    # no produzca grupos duplicados.
    def test_crear_roles_no_duplica_grupos(self):

        # Ejecuta nuevamente la función dos veces.
        crear_roles()
        crear_roles()

        # Cuenta los grupos que tengan alguno de los dos nombres definidos.
        # El resultado esperado es dos: Cliente y Administrador.
        self.assertEqual(
            Group.objects.filter(
                name__in=[ROL_CLIENTE, ROL_ADMINISTRADOR]
            ).count(),
            2
        )

    # PRUEBA 13:
    # Comprueba que la función es_administrador
    # identifique correctamente quién es administrador y quién es cliente.
    def test_es_administrador(self):

        # Comprueba que el administrador sea reconocido como administrador.
        self.assertTrue(es_administrador(self.admin))

        # Comprueba que el cliente no sea reconocido como administrador.
        self.assertFalse(es_administrador(self.cliente))

    # PRUEBA 14:
    # Comprueba que un cliente normal no pueda ejecutar
    # la funcionalidad administrativa de carga de datos.
    def test_cliente_no_puede_inicializar_datos(self):

        # Inicia sesión como cliente.
        self.client.force_login(self.cliente)

        # Intenta acceder a la funcionalidad de inicialización.
        respuesta = self.client.get(reverse("inicializar"))

        # Comprueba que el sistema lo redirija al inicio.
        # El cliente no tiene el permiso administrativo necesario.
        self.assertRedirects(respuesta, reverse("inicio"))

    # PRUEBA 15:
    # Comprueba que un usuario administrador sí pueda
    # acceder a la funcionalidad de carga de datos de ejemplo.
    def test_administrador_puede_inicializar_datos(self):

        # Inicia sesión como administrador.
        self.client.force_login(self.admin)

        # Accede a la funcionalidad de inicialización.
        respuesta = self.client.get(reverse("inicializar"))

        # Comprueba que, después de ejecutarla,
        # el sistema redirija al catálogo de productos.
        self.assertRedirects(
            respuesta,
            reverse("lista_productos")
        )

    # PRUEBA 16:
    # Comprueba que un usuario normal no tenga acceso
    # al panel administrativo de gestión de productos.
    def test_cliente_no_entra_al_panel_administrativo(self):

        # Inicia sesión como cliente.
        self.client.force_login(self.cliente)

        # Intenta acceder directamente a la URL administrativa de productos.
        respuesta = self.client.get(
            "/admin/app_catalogo/producto/"
        )

        # Comprueba que Django responda con una redirección.
        # Esto indica que el usuario no tiene autorización
        # para acceder al panel administrativo.
        self.assertEqual(respuesta.status_code, 302)
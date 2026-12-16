
from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from .models import Perfil
from .permisos import (
    ROL_ADMINISTRADOR,
    ROL_CLIENTE,
    crear_roles,
    es_administrador,
)


# Datos válidos que reutilizaremos en las pruebas de registro.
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


# Comprueba el registro de los usuarios y sus perfiles.
class RegistroTests(TestCase):

    def test_registro_valido_crea_usuario_perfil_rol_y_sesion(self):

        # Envía los datos como si un cliente completara el formulario.
        respuesta = self.client.post(
            reverse("registro"),
            DATOS_VALIDOS
        )

        self.assertRedirects(respuesta, reverse("inicio"))

        # Comprueba que el usuario y su perfil quedaron registrados.
        usuario = User.objects.get(username="laura")

        self.assertTrue(
            Perfil.objects.filter(
                usuario=usuario,
                barrio="San Fernando"
            ).exists()
        )

        # Comprueba que se asignó automáticamente el rol Cliente.
        self.assertTrue(
            usuario.groups.filter(name=ROL_CLIENTE).exists()
        )

        # Comprueba que el registro dejó la sesión iniciada.
        self.assertEqual(
            self.client.get(reverse("perfil")).status_code,
            200
        )

    def test_contrasenas_distintas_no_crean_usuario(self):

        # Cambia la segunda contraseña para provocar un error.
        datos = {
            **DATOS_VALIDOS,
            "password2": "otra-clave"
        }

        respuesta = self.client.post(reverse("registro"), datos)

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(
            respuesta,
            "Las contraseñas no coinciden."
        )

        self.assertFalse(
            User.objects.filter(username="laura").exists()
        )

    def test_usuario_duplicado_es_rechazado(self):

        # Crea previamente un usuario con el mismo nombre.
        User.objects.create_user(
            "laura",
            "otro@correo.example",
            "ClaveSegura#2026"
        )

        respuesta = self.client.post(
            reverse("registro"),
            DATOS_VALIDOS
        )

        self.assertContains(
            respuesta,
            "Ese nombre de usuario ya está en uso."
        )

        self.assertEqual(
            User.objects.filter(username="laura").count(),
            1
        )

    def test_correo_invalido_es_rechazado(self):

        # Envía un correo que no cumple la validación del proyecto.
        datos = {
            **DATOS_VALIDOS,
            "email": "sin-arroba"
        }

        respuesta = self.client.post(reverse("registro"), datos)

        self.assertContains(
            respuesta,
            "El correo electrónico no es válido."
        )

        self.assertFalse(
            User.objects.filter(username="laura").exists()
        )

    def test_telefono_debe_tener_diez_digitos(self):

        # Comprueba la validación del celular colombiano.
        datos = {
            **DATOS_VALIDOS,
            "telefono": "30012345"
        }

        respuesta = self.client.post(reverse("registro"), datos)

        self.assertContains(
            respuesta,
            "El teléfono debe contener exactamente 10 dígitos."
        )

        self.assertFalse(
            User.objects.filter(username="laura").exists()
        )


# Comprueba el funcionamiento del inicio y cierre de sesión.
class SesionTests(TestCase):

    def setUp(self):

        # Crea un usuario para utilizarlo en las pruebas de autenticación.
        self.usuario = User.objects.create_user(
            "carlos",
            "carlos@correo.example",
            "ClaveSegura#2026"
        )

    def test_login_correcto(self):

        respuesta = self.client.post(
            reverse("login"),
            {
                "username": "carlos",
                "password": "ClaveSegura#2026"
            }
        )

        self.assertRedirects(respuesta, reverse("inicio"))

    def test_login_incorrecto_muestra_error(self):

        respuesta = self.client.post(
            reverse("login"),
            {
                "username": "carlos",
                "password": "incorrecta"
            }
        )

        self.assertContains(
            respuesta,
            "Usuario o contraseña incorrectos."
        )

    def test_pagina_protegida_redirige_al_login(self):

        # Un visitante anónimo intenta entrar al perfil.
        respuesta = self.client.get(reverse("perfil"))

        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("login"), respuesta.url)

    def test_login_vuelve_a_la_pagina_solicitada(self):

        destino = reverse("perfil")

        respuesta = self.client.post(
            reverse("login"),
            {
                "username": "carlos",
                "password": "ClaveSegura#2026",
                "next": destino
            }
        )

        self.assertRedirects(respuesta, destino)

    def test_login_no_redirige_a_sitios_externos(self):

        # Intenta utilizar un destino externo manipulado.
        respuesta = self.client.post(
            reverse("login"),
            {
                "username": "carlos",
                "password": "ClaveSegura#2026",
                "next": "https://sitio-malicioso.example/"
            }
        )

        self.assertRedirects(respuesta, reverse("inicio"))

    def test_logout_solo_acepta_post(self):

        self.client.force_login(self.usuario)

        # GET no debe permitir cerrar la sesión.
        self.assertEqual(
            self.client.get(reverse("logout")).status_code,
            405
        )

        # POST sí debe permitir cerrar la sesión.
        respuesta = self.client.post(reverse("logout"))

        self.assertRedirects(respuesta, reverse("inicio"))

        # Comprueba que el usuario ya no pueda acceder al perfil.
        self.assertEqual(
            self.client.get(reverse("perfil")).status_code,
            302
        )


# Comprueba los roles de cliente y administrador.
class RolesTests(TestCase):

    def setUp(self):

        # Obtiene o crea los grupos definidos por el proyecto.
        self.cliente_rol, self.admin_rol = crear_roles()

        # Crea un usuario normal y le asigna el grupo Cliente.
        self.cliente = User.objects.create_user(
            "cliente",
            "cliente@correo.example",
            "ClaveSegura#2026"
        )
        self.cliente.groups.add(self.cliente_rol)

        # Crea un usuario administrador.
        self.admin = User.objects.create_user(
            "admin1",
            "admin@correo.example",
            "ClaveSegura#2026",
            is_staff=True
        )
        self.admin.groups.add(self.admin_rol)

    def test_crear_roles_no_duplica_grupos(self):

        # Ejecutar varias veces la función no debe crear duplicados.
        crear_roles()
        crear_roles()

        self.assertEqual(
            Group.objects.filter(
                name__in=[ROL_CLIENTE, ROL_ADMINISTRADOR]
            ).count(),
            2
        )

    def test_es_administrador(self):

        self.assertTrue(es_administrador(self.admin))
        self.assertFalse(es_administrador(self.cliente))

    def test_cliente_no_puede_inicializar_datos(self):

        self.client.force_login(self.cliente)

        respuesta = self.client.get(reverse("inicializar"))

        self.assertRedirects(respuesta, reverse("inicio"))

    def test_administrador_puede_inicializar_datos(self):

        self.client.force_login(self.admin)

        respuesta = self.client.get(reverse("inicializar"))

        self.assertRedirects(
            respuesta,
            reverse("lista_productos")
        )

    def test_cliente_no_entra_al_panel_administrativo(self):

        self.client.force_login(self.cliente)

        respuesta = self.client.get(
            "/admin/app_catalogo/producto/"
        )

        self.assertEqual(respuesta.status_code, 302)


from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from app_catalogo.models import Servicio
from app_usuarios.models import Mascota

from .models import Cita


# Calcula una fecha futura para que las pruebas no dependan del día actual.
def proxima_fecha(dia_semana, hora=10, minuto=0):

    # Obtiene la fecha y hora actuales de Colombia.
    ahora = timezone.localtime()

    # Calcula los días que faltan para el día solicitado.
    dias = (dia_semana - ahora.weekday()) % 7 or 7

    # Obtiene una fecha futura y fija la hora de la cita.
    fecha = ahora + timedelta(days=dias)

    return fecha.replace(
        hour=hora,
        minute=minuto,
        second=0,
        microsecond=0
    )


# Convierte una fecha en el formato que recibe datetime-local.
def como_texto(fecha):
    return fecha.strftime("%Y-%m-%dT%H:%M")


# Comprueba las reglas de agendamiento y cancelación.
class AgendaTests(TestCase):

    def setUp(self):

        # Crea un servicio activo para las pruebas.
        self.servicio = Servicio.objects.create(
            nombre="Baño y corte",
            tipo="PELUQUERIA",
            precio=65000
        )

        # Crea dos clientes diferentes.
        self.usuario = User.objects.create_user(
            "marta",
            "marta@correo.example",
            "ClaveSegura#2026"
        )

        self.otro = User.objects.create_user(
            "jorge",
            "jorge@correo.example",
            "ClaveSegura#2026"
        )

        # Cada cliente tiene su propia mascota.
        self.mascota = Mascota.objects.create(
            propietario=self.usuario,
            nombre="Rocky",
            especie="PERRO"
        )

        # Guarda la dirección del formulario de agendamiento.
        self.url = reverse(
            "agendar",
            args=[self.servicio.id]
        )

    def solicitar(self, fecha_texto, mascota=None):

        # Utiliza la mascota del primer cliente si no se indica otra.
        mascota = mascota or self.mascota

        # Simula el envío del formulario de agendamiento.
        return self.client.post(
            self.url,
            {
                "mascota": mascota.id,
                "fecha_hora": fecha_texto,
                "observaciones": ""
            }
        )

    def test_agendar_exige_iniciar_sesion(self):

        # Un visitante intenta abrir el formulario.
        respuesta = self.client.get(self.url)

        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("login"), respuesta.url)

    def test_sin_mascotas_se_envia_a_registrar_una(self):

        # Inicia sesión con un usuario que no tiene mascotas.
        self.client.force_login(self.otro)

        respuesta = self.client.get(self.url)

        self.assertRedirects(
            respuesta,
            reverse("nueva_mascota")
        )

    def test_cita_valida_queda_solicitada(self):

        self.client.force_login(self.usuario)

        # Programa una cita futura para un martes a las 10:00.
        fecha = como_texto(proxima_fecha(dia_semana=1))

        respuesta = self.solicitar(fecha)

        self.assertRedirects(
            respuesta,
            reverse("mis_citas")
        )

        cita = Cita.objects.get()

        self.assertEqual(cita.estado, "SOLICITADA")
        self.assertEqual(cita.cliente, self.usuario)

    def test_domingo_es_rechazado(self):

        self.client.force_login(self.usuario)

        fecha = como_texto(
            proxima_fecha(dia_semana=6)
        )

        respuesta = self.solicitar(fecha)

        self.assertContains(
            respuesta,
            "No atendemos los domingos."
        )

        self.assertEqual(Cita.objects.count(), 0)

    def test_horario_fuera_de_atencion_es_rechazado(self):

        self.client.force_login(self.usuario)

        # Intenta reservar a las 7 de la noche.
        fecha = como_texto(
            proxima_fecha(dia_semana=2, hora=19)
        )

        respuesta = self.solicitar(fecha)

        self.assertContains(
            respuesta,
            "El horario de atención es de 8:00 a.m. a 5:00 p.m."
        )

        self.assertEqual(Cita.objects.count(), 0)

    def test_minutos_distintos_de_cero_o_treinta_son_rechazados(self):

        self.client.force_login(self.usuario)

        fecha = como_texto(
            proxima_fecha(
                dia_semana=2,
                hora=10,
                minuto=15
            )
        )

        respuesta = self.solicitar(fecha)

        self.assertContains(
            respuesta,
            "Las citas se programan en punto o y media."
        )

        self.assertEqual(Cita.objects.count(), 0)

    def test_fecha_con_menos_de_una_hora_es_rechazada(self):

        self.client.force_login(self.usuario)

        # Crea una fecha que solamente tiene 30 minutos de anticipación.
        fecha = como_texto(
            timezone.localtime() + timedelta(minutes=30)
        )

        respuesta = self.solicitar(fecha)

        self.assertContains(
            respuesta,
            "La cita debe programarse con al menos una hora de anticipación."
        )

        self.assertEqual(Cita.objects.count(), 0)

    def test_fecha_con_formato_invalido_es_rechazada(self):

        self.client.force_login(self.usuario)

        respuesta = self.solicitar("mañana a las tres")

        self.assertContains(
            respuesta,
            "Indique una fecha y hora válidas."
        )

        self.assertEqual(Cita.objects.count(), 0)

    def test_el_mismo_horario_no_se_puede_reservar_dos_veces(self):

        # El primer cliente reserva un horario.
        fecha = como_texto(
            proxima_fecha(dia_semana=3)
        )

        self.client.force_login(self.usuario)
        self.solicitar(fecha)

        # El segundo cliente intenta reservar el mismo servicio y horario.
        otra_mascota = Mascota.objects.create(
            propietario=self.otro,
            nombre="Luna",
            especie="GATO"
        )

        self.client.force_login(self.otro)

        respuesta = self.solicitar(
            fecha,
            mascota=otra_mascota
        )

        self.assertContains(
            respuesta,
            "Ese horario ya está reservado"
        )

        self.assertEqual(Cita.objects.count(), 1)

    def test_un_horario_cancelado_vuelve_a_quedar_libre(self):

        fecha = como_texto(
            proxima_fecha(dia_semana=4)
        )

        # El primer cliente reserva la cita.
        self.client.force_login(self.usuario)
        self.solicitar(fecha)

        cita = Cita.objects.get()

        # Cancela su propia cita.
        respuesta = self.client.post(
            reverse("cancelar_cita", args=[cita.id])
        )

        self.assertRedirects(
            respuesta,
            reverse("mis_citas")
        )

        cita.refresh_from_db()
        self.assertEqual(cita.estado, "CANCELADA")

        # Intenta reservar nuevamente el mismo horario.
        self.client.force_login(self.otro)

        otra_mascota = Mascota.objects.create(
            propietario=self.otro,
            nombre="Luna",
            especie="GATO"
        )

        self.solicitar(
            fecha,
            mascota=otra_mascota
        )

        # Debe existir una cita cancelada y otra activa.
        self.assertEqual(
            Cita.objects.exclude(estado="CANCELADA").count(),
            1
        )

    def test_no_se_puede_agendar_con_mascota_de_otro_cliente(self):

        # El otro cliente inicia sesión y tiene su propia mascota.
        self.client.force_login(self.otro)

        Mascota.objects.create(
            propietario=self.otro,
            nombre="Luna",
            especie="GATO"
        )

        # Intenta utilizar la mascota de Marta.
        fecha = como_texto(
            proxima_fecha(dia_semana=1)
        )

        respuesta = self.solicitar(
            fecha,
            mascota=self.mascota
        )

        self.assertContains(
            respuesta,
            "Seleccione una de sus mascotas."
        )

        self.assertEqual(Cita.objects.count(), 0)

    def test_no_se_puede_cancelar_cita_de_otro_cliente(self):

        # Marta agenda una cita.
        self.client.force_login(self.usuario)

        fecha = como_texto(
            proxima_fecha(dia_semana=1)
        )

        self.solicitar(fecha)

        cita = Cita.objects.get()

        # Jorge intenta cancelar la cita de Marta.
        self.client.force_login(self.otro)

        respuesta = self.client.post(
            reverse("cancelar_cita", args=[cita.id])
        )

        self.assertEqual(respuesta.status_code, 404)

    def test_cancelar_cita_solo_acepta_post(self):

        self.client.force_login(self.usuario)

        fecha = como_texto(
            proxima_fecha(dia_semana=2)
        )

        self.solicitar(fecha)

        cita = Cita.objects.get()

        # GET no debe permitir cancelar una cita.
        respuesta = self.client.get(
            reverse("cancelar_cita", args=[cita.id])
        )

        self.assertEqual(respuesta.status_code, 405)
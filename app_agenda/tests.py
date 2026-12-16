
# timedelta permite sumar o restar cantidades de tiempo a una fecha.
from datetime import timedelta

# User permite crear usuarios para simular clientes diferentes.
from django.contrib.auth.models import User

# TestCase proporciona las herramientas para ejecutar pruebas con Django
# y utiliza una base de datos temporal durante su ejecución.
from django.test import TestCase

# reverse permite obtener una URL mediante el nombre definido en urls.py.
from django.urls import reverse

# timezone proporciona funciones para trabajar con fechas y horas
# respetando la zona horaria configurada en Django.
from django.utils import timezone

# Importa el modelo Servicio porque las citas necesitan un servicio.
from app_catalogo.models import Servicio

# Importa el modelo Mascota porque cada cita debe estar asociada
# a una mascota que pertenezca al cliente.
from app_usuarios.models import Mascota

# Importa el modelo Cita que será utilizado para crear y consultar citas.
from .models import Cita


# Calcula una fecha futura para que las pruebas no dependan del día actual.
def proxima_fecha(dia_semana, hora=10, minuto=0):

    # Obtiene la fecha y hora actuales según la zona horaria del proyecto.
    # En este proyecto está configurada America/Bogota.
    ahora = timezone.localtime()

    # Calcula cuántos días faltan para llegar al día solicitado.
    # weekday() devuelve 0 para lunes y 6 para domingo.
    # El operador % 7 permite ajustar el resultado al ciclo semanal.
    # El or 7 hace que, si coincide con el día actual, utilice la semana siguiente.
    dias = (dia_semana - ahora.weekday()) % 7 or 7

    # Obtiene una fecha futura sumándole los días calculados a la fecha actual.
    fecha = ahora + timedelta(days=dias)

    # Establece la hora y los minutos indicados.
    # También pone los segundos y microsegundos en cero.
    return fecha.replace(
        hour=hora,
        minute=minuto,
        second=0,
        microsecond=0
    )


# Convierte una fecha de Python al formato que recibe el campo HTML datetime-local.
# Ejemplo: 2027-01-12T10:00.
def como_texto(fecha):
    return fecha.strftime("%Y-%m-%dT%H:%M")


# Agrupa las pruebas relacionadas con el funcionamiento de la agenda.
class AgendaTests(TestCase):

    # setUp se ejecuta antes de cada prueba.
    # Aquí se crean los datos necesarios para que cada prueba
    # pueda ejecutarse de manera independiente.
    def setUp(self):

        # Crea un servicio de peluquería para utilizarlo en las citas.
        self.servicio = Servicio.objects.create(
            nombre="Baño y corte",
            tipo="PELUQUERIA",
            precio=65000
        )

        # Crea el primer cliente que se utilizará en las pruebas.
        self.usuario = User.objects.create_user(
            "marta",
            "marta@correo.example",
            "ClaveSegura#2026"
        )

        # Crea un segundo cliente.
        # Tener dos usuarios permite comprobar que no puedan
        # utilizar las mascotas ni cancelar las citas del otro.
        self.otro = User.objects.create_user(
            "jorge",
            "jorge@correo.example",
            "ClaveSegura#2026"
        )

        # Crea una mascota que pertenece al primer cliente.
        self.mascota = Mascota.objects.create(
            propietario=self.usuario,
            nombre="Rocky",
            especie="PERRO"
        )

        # Obtiene la URL de agendamiento utilizando el nombre de la ruta.
        # args contiene el ID del servicio que se desea agendar.
        self.url = reverse(
            "agendar",
            args=[self.servicio.id]
        )

    # Método auxiliar para simular el envío del formulario de agendamiento.
    # Recibe la fecha y, opcionalmente, una mascota diferente.
    def solicitar(self, fecha_texto, mascota=None):

        # Si no se proporciona una mascota, utiliza la mascota de Marta.
        mascota = mascota or self.mascota

        # Simula el envío de un formulario mediante el método POST.
        # Se envían el ID de la mascota, la fecha y las observaciones.
        return self.client.post(
            self.url,
            {
                "mascota": mascota.id,
                "fecha_hora": fecha_texto,
                "observaciones": ""
            }
        )

    # PRUEBA 1:
    # Comprueba que un visitante sin iniciar sesión no pueda acceder
    # al formulario para solicitar una cita.
    def test_agendar_exige_iniciar_sesion(self):

        # Realiza una solicitud GET como visitante anónimo.
        respuesta = self.client.get(self.url)

        # Comprueba que Django responde con 302, que representa una redirección.
        self.assertEqual(respuesta.status_code, 302)

        # Comprueba que la dirección de redirección contiene la URL del login.
        self.assertIn(reverse("login"), respuesta.url)

    # PRUEBA 2:
    # Comprueba que un cliente sin mascotas sea enviado al formulario
    # para registrar una mascota antes de solicitar una cita.
    def test_sin_mascotas_se_envia_a_registrar_una(self):

        # Inicia sesión con Jorge, quien no tiene mascotas al comenzar la prueba.
        self.client.force_login(self.otro)

        # Intenta acceder al formulario de agendamiento.
        respuesta = self.client.get(self.url)

        # Comprueba que el sistema redirige al formulario de nueva mascota.
        self.assertRedirects(
            respuesta,
            reverse("nueva_mascota")
        )

    # PRUEBA 3:
    # Comprueba que una solicitud válida cree una cita correctamente
    # y que esta quede inicialmente en estado SOLICITADA.
    def test_cita_valida_queda_solicitada(self):

        # Inicia sesión con Marta.
        self.client.force_login(self.usuario)

        # Calcula una fecha futura para un martes a las 10:00.
        # El número 1 representa el martes.
        fecha = como_texto(proxima_fecha(dia_semana=1))

        # Simula que Marta envía el formulario con esa fecha.
        respuesta = self.solicitar(fecha)

        # Comprueba que, después de solicitar la cita,
        # el sistema redirige a la página de sus citas.
        self.assertRedirects(
            respuesta,
            reverse("mis_citas")
        )

        # Consulta la cita que acaba de guardarse en la base de datos.
        cita = Cita.objects.get()

        # Comprueba que la cita comienza con estado SOLICITADA.
        self.assertEqual(cita.estado, "SOLICITADA")

        # Comprueba que la cita pertenece a Marta.
        self.assertEqual(cita.cliente, self.usuario)

    # PRUEBA 4:
    # Comprueba que el sistema rechace las solicitudes de citas
    # cuando el día seleccionado sea domingo.
    def test_domingo_es_rechazado(self):

        # Inicia sesión con Marta.
        self.client.force_login(self.usuario)

        # Calcula una fecha futura para un domingo.
        # El número 6 representa el domingo.
        fecha = como_texto(
            proxima_fecha(dia_semana=6)
        )

        # Intenta solicitar una cita para ese día.
        respuesta = self.solicitar(fecha)

        # Comprueba que el sistema muestre el mensaje de rechazo.
        self.assertContains(
            respuesta,
            "No atendemos los domingos."
        )

        # Comprueba que no se haya creado ninguna cita.
        self.assertEqual(Cita.objects.count(), 0)

    # PRUEBA 5:
    # Comprueba que el sistema rechace las citas solicitadas
    # fuera del horario de atención.
    def test_horario_fuera_de_atencion_es_rechazado(self):

        # Inicia sesión con Marta.
        self.client.force_login(self.usuario)

        # Calcula una fecha futura para el miércoles a las 7 de la noche.
        # El número 2 representa el miércoles.
        fecha = como_texto(
            proxima_fecha(dia_semana=2, hora=19)
        )

        # Intenta solicitar una cita fuera del horario permitido.
        respuesta = self.solicitar(fecha)

        # Comprueba que se muestre el mensaje que informa el horario permitido.
        self.assertContains(
            respuesta,
            "El horario de atención es de 8:00 a.m. a 5:00 p.m."
        )

        # Comprueba que el sistema no haya guardado la cita.
        self.assertEqual(Cita.objects.count(), 0)

    # PRUEBA 6:
    # Comprueba que las citas solamente puedan programarse
    # en horas exactas o en intervalos de treinta minutos.
    def test_minutos_distintos_de_cero_o_treinta_son_rechazados(self):

        # Inicia sesión con Marta.
        self.client.force_login(self.usuario)

        # Calcula una fecha futura para las 10:15.
        # El minuto 15 no está permitido por las reglas del negocio.
        fecha = como_texto(
            proxima_fecha(
                dia_semana=2,
                hora=10,
                minuto=15
            )
        )

        # Intenta solicitar una cita a las 10:15.
        respuesta = self.solicitar(fecha)

        # Comprueba que el sistema informe que solamente se permiten
        # citas en punto o a los treinta minutos.
        self.assertContains(
            respuesta,
            "Las citas se programan en punto o y media."
        )

        # Comprueba que la cita no se haya guardado.
        self.assertEqual(Cita.objects.count(), 0)

    # PRUEBA 7:
    # Comprueba que no se puedan solicitar citas con menos de una hora
    # de anticipación respecto al momento actual.
    def test_fecha_con_menos_de_una_hora_es_rechazada(self):

        # Inicia sesión con Marta.
        self.client.force_login(self.usuario)

        # Calcula una fecha que se encuentra solamente treinta minutos
        # después de la hora actual.
        fecha = como_texto(
            timezone.localtime() + timedelta(minutes=30)
        )

        # Intenta solicitar la cita con esa anticipación.
        respuesta = self.solicitar(fecha)

        # Comprueba que aparezca el mensaje de anticipación mínima.
        self.assertContains(
            respuesta,
            "La cita debe programarse con al menos una hora de anticipación."
        )

        # Comprueba que no se haya creado ninguna cita.
        self.assertEqual(Cita.objects.count(), 0)

    # PRUEBA 8:
    # Comprueba que el sistema rechace fechas escritas
    # en un formato diferente al que espera el formulario.
    def test_fecha_con_formato_invalido_es_rechazada(self):

        # Inicia sesión con Marta.
        self.client.force_login(self.usuario)

        # Envía un texto que no cumple el formato de fecha y hora esperado.
        respuesta = self.solicitar("mañana a las tres")

        # Comprueba que el sistema muestre un mensaje de fecha inválida.
        self.assertContains(
            respuesta,
            "Indique una fecha y hora válidas."
        )

        # Comprueba que la información inválida no haya generado una cita.
        self.assertEqual(Cita.objects.count(), 0)

    # PRUEBA 9:
    # Comprueba que dos clientes no puedan reservar el mismo servicio
    # para exactamente la misma fecha y hora.
    def test_el_mismo_horario_no_se_puede_reservar_dos_veces(self):

        # Calcula una fecha futura para un jueves.
        fecha = como_texto(
            proxima_fecha(dia_semana=3)
        )

        # Marta inicia sesión y solicita la primera cita.
        self.client.force_login(self.usuario)
        self.solicitar(fecha)

        # Crea una mascota que pertenece a Jorge.
        # Se utiliza para simular una segunda solicitud legítima.
        otra_mascota = Mascota.objects.create(
            propietario=self.otro,
            nombre="Luna",
            especie="GATO"
        )

        # Cambia la sesión al segundo cliente.
        self.client.force_login(self.otro)

        # Jorge intenta reservar el mismo servicio a la misma hora.
        respuesta = self.solicitar(
            fecha,
            mascota=otra_mascota
        )

        # Comprueba que el sistema informe que ese horario ya está reservado.
        self.assertContains(
            respuesta,
            "Ese horario ya está reservado"
        )

        # Comprueba que solamente exista la primera cita.
        self.assertEqual(Cita.objects.count(), 1)

    # PRUEBA 10:
    # Comprueba que cuando una cita se cancela, su horario
    # pueda utilizarse nuevamente para otra solicitud.
    def test_un_horario_cancelado_vuelve_a_quedar_libre(self):

        # Calcula una fecha futura para un viernes.
        fecha = como_texto(
            proxima_fecha(dia_semana=4)
        )

        # Marta inicia sesión y reserva el horario.
        self.client.force_login(self.usuario)
        self.solicitar(fecha)

        # Obtiene la cita que acaba de crear.
        cita = Cita.objects.get()

        # Envía una solicitud POST para cancelar la cita de Marta.
        respuesta = self.client.post(
            reverse("cancelar_cita", args=[cita.id])
        )

        # Comprueba que el sistema redirige a la lista de citas.
        self.assertRedirects(
            respuesta,
            reverse("mis_citas")
        )

        # Actualiza el objeto para consultar el estado guardado en la BD.
        # refresh_from_db evita utilizar información que pueda estar desactualizada.
        cita.refresh_from_db()

        # Comprueba que el estado de la cita ahora sea CANCELADA.
        self.assertEqual(cita.estado, "CANCELADA")

        # Jorge inicia sesión para intentar reservar el mismo horario.
        self.client.force_login(self.otro)

        # Crea una mascota que pertenece a Jorge.
        otra_mascota = Mascota.objects.create(
            propietario=self.otro,
            nombre="Luna",
            especie="GATO"
        )

        # Solicita nuevamente el mismo servicio y horario.
        self.solicitar(
            fecha,
            mascota=otra_mascota
        )

        # Comprueba que ahora exista una cita activa.
        # La primera cita permanece registrada como CANCELADA,
        # pero ya no ocupa el horario.
        self.assertEqual(
            Cita.objects.exclude(estado="CANCELADA").count(),
            1
        )

    # PRUEBA 11:
    # Comprueba que un cliente no pueda solicitar una cita
    # utilizando la mascota que pertenece a otra persona.
    def test_no_se_puede_agendar_con_mascota_de_otro_cliente(self):

        # Jorge inicia sesión.
        self.client.force_login(self.otro)

        # Crea una mascota que pertenece a Jorge.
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

        # Comprueba que el sistema rechace la mascota ajena.
        self.assertContains(
            respuesta,
            "Seleccione una de sus mascotas."
        )

        # Comprueba que no se haya creado una cita.
        self.assertEqual(Cita.objects.count(), 0)

    # PRUEBA 12:
    # Comprueba que un cliente no pueda cancelar una cita
    # que pertenece a otro cliente.
    def test_no_se_puede_cancelar_cita_de_otro_cliente(self):

        # Marta inicia sesión.
        self.client.force_login(self.usuario)

        # Calcula una fecha futura para solicitar una cita válida.
        fecha = como_texto(
            proxima_fecha(dia_semana=1)
        )

        # Marta crea su cita.
        self.solicitar(fecha)

        # Obtiene la cita creada.
        cita = Cita.objects.get()

        # Jorge inicia sesión y deja de actuar como Marta.
        self.client.force_login(self.otro)

        # Jorge intenta cancelar la cita de Marta.
        respuesta = self.client.post(
            reverse("cancelar_cita", args=[cita.id])
        )

        # Comprueba que Django responda con 404.
        # La vista busca la cita utilizando también el cliente actual.
        # Por tanto, la cita de Marta no aparece como un recurso accesible para Jorge.
        self.assertEqual(respuesta.status_code, 404)

    # PRUEBA 13:
    # Comprueba que la acción de cancelar una cita solamente
    # pueda ejecutarse mediante una solicitud POST.
    def test_cancelar_cita_solo_acepta_post(self):

        # Inicia sesión con Marta.
        self.client.force_login(self.usuario)

        # Calcula una fecha futura válida.
        fecha = como_texto(
            proxima_fecha(dia_semana=2)
        )

        # Crea una cita para Marta.
        self.solicitar(fecha)

        # Obtiene la cita para utilizar su ID en la URL de cancelación.
        cita = Cita.objects.get()

        # Intenta cancelar la cita mediante una solicitud GET.
        # GET se utiliza para consultar información, no para modificarla.
        respuesta = self.client.get(
            reverse("cancelar_cita", args=[cita.id])
        )

        # Comprueba que el servidor devuelva 405 (método no permitido).
        # Esto ocurre porque la vista de cancelación exige POST.
        self.assertEqual(respuesta.status_code, 405)
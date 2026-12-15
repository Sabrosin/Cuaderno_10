
from django.contrib import admin

from .models import Cita


# Configura la administración de las citas de los clientes.
class CitaAdmin(admin.ModelAdmin):

    # Muestra el servicio, mascota, cliente, fecha y estado.
    list_display = (
        "servicio",
        "mascota",
        "cliente",
        "fecha_hora",
        "estado"
    )

    # Permite filtrar citas por estado y tipo de servicio.
    list_filter = ("estado", "servicio__tipo")

    # Permite buscar citas por mascota o nombre de usuario del cliente.
    search_fields = ("mascota__nombre", "cliente__username")

    # Permite cambiar el estado de las citas desde el listado.
    list_editable = ("estado",)


# Registra las citas en el panel de administración.
admin.site.register(Cita, CitaAdmin)

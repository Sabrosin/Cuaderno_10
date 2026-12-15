
from django.contrib import admin

from .models import Mascota, Perfil


# Configura la visualización y búsqueda de los perfiles de usuario.
class PerfilAdmin(admin.ModelAdmin):

    # Muestra el usuario, teléfono y barrio de cada perfil.
    list_display = ("usuario", "telefono", "barrio")

    # Permite buscar perfiles por usuario, teléfono o barrio.
    search_fields = ("usuario__username", "telefono", "barrio")


# Configura la administración de las mascotas registradas.
class MascotaAdmin(admin.ModelAdmin):

    # Muestra los datos principales y el propietario de cada mascota.
    list_display = (
        "nombre",
        "especie",
        "raza",
        "edad_anios",
        "propietario"
    )

    # Permite filtrar las mascotas por especie.
    list_filter = ("especie",)

    # Permite buscar mascotas por nombre o propietario.
    search_fields = ("nombre", "propietario__username")


# Registra los modelos en el panel de administración.
admin.site.register(Perfil, PerfilAdmin)
admin.site.register(Mascota, MascotaAdmin)

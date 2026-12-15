from django.urls import path

from . import views


urlpatterns = [

    # Permite abrir el formulario para agendar una cita.
    path(
        "agendar/<int:servicio_id>/",
        views.agendar,
        name="agendar"
    ),

    # Permite consultar las citas del usuario autenticado.
    path(
        "mis-citas/",
        views.mis_citas,
        name="mis_citas"
    ),

    # Recibe el ID de la cita que se desea cancelar.
    path(
        "cancelar/<int:id>/",
        views.cancelar_cita,
        name="cancelar_cita"
    ),

]
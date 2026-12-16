
from django.urls import path, reverse_lazy
from django.contrib.auth import views as auth_views

from . import views


urlpatterns = [

    # Permite registrar una cuenta de cliente.
    path(
        'registro/',
        views.registro,
        name='registro'
    ),

    # Permite iniciar sesión.
    path(
        'login/',
        views.iniciar_sesion,
        name='login'
    ),

    # Permite cerrar sesión mediante POST.
    path(
        'logout/',
        views.cerrar_sesion,
        name='logout'
    ),

    # Permite consultar y modificar el perfil.
    path(
        'perfil/',
        views.perfil,
        name='perfil'
    ),

    # Permite registrar una mascota.
    path(
        'mascotas/nueva/',
        views.nueva_mascota,
        name='nueva_mascota'
    ),

    # Muestra el formulario para solicitar la recuperación.
    path(
        'recuperar-clave/',
        auth_views.PasswordResetView.as_view(
            template_name='app_usuarios/password_reset_form.html',
            email_template_name='app_usuarios/password_reset_email.html',
            subject_template_name='app_usuarios/password_reset_subject.txt',
            success_url=reverse_lazy('password_reset_done')
        ),
        name='password_reset'
    ),

    # Informa que se procesó la solicitud de recuperación.
    path(
        'recuperar-clave/enviado/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='app_usuarios/password_reset_done.html'
        ),
        name='password_reset_done'
    ),

    # Permite establecer una contraseña nueva usando el enlace recibido.
    path(
        'restablecer-clave/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='app_usuarios/password_reset_confirm.html',
            success_url=reverse_lazy('password_reset_complete')
        ),
        name='password_reset_confirm'
    ),

    # Confirma que la contraseña fue modificada.
    path(
        'clave-restablecida/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='app_usuarios/password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),

]

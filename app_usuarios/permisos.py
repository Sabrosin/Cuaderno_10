from functools import wraps

from django.contrib import messages
from django.contrib.auth.models import Group, Permission
from django.shortcuts import redirect


ROL_CLIENTE = "Cliente"
ROL_ADMINISTRADOR = "Administrador"


def crear_roles():
    """
    Crea los grupos Cliente y Administrador si todavía no existen.
    """

    cliente, _ = Group.objects.get_or_create(name=ROL_CLIENTE)

    administrador, _ = Group.objects.get_or_create(
        name=ROL_ADMINISTRADOR
    )

    # Obtener los permisos de las cuatro aplicaciones del proyecto.
    permisos = Permission.objects.filter(
        content_type__app_label__in=[
            "app_usuarios",
            "app_catalogo",
            "app_pedidos",
            "app_agenda",
        ]
    )

    # Asignar los permisos al grupo Administrador.
    administrador.permissions.set(permisos)

    return cliente, administrador


def es_administrador(usuario):
    """
    Comprueba si el usuario es superusuario
    o pertenece al grupo Administrador.
    """

    if not usuario.is_authenticated:
        return False

    return (
        usuario.is_superuser
        or usuario.groups.filter(
            name=ROL_ADMINISTRADOR
        ).exists()
    )


def solo_administradores(vista):
    """
    Decorador que permite entrar únicamente
    a los usuarios administradores.
    """

    @wraps(vista)
    def envoltura(request, *args, **kwargs):

        if not es_administrador(request.user):

            messages.error(
                request,
                "Esta sección es solo para administradores."
            )

            return redirect("inicio")

        return vista(request, *args, **kwargs)

    return envoltura
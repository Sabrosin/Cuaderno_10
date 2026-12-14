from .carrito import cantidad_total


def datos_carrito(request):
    """
    Hace que carrito_cantidad esté disponible
    en todas las plantillas del proyecto.
    """
    return {
        "carrito_cantidad": cantidad_total(request)
    }
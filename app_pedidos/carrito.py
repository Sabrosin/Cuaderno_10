"""
Funciones para manejar el carrito de compras guardado
en la sesión del usuario.
"""

from decimal import Decimal

from app_catalogo.models import Producto


CLAVE_SESION = "carrito"


def leer(request):
    """Obtiene el carrito actual o devuelve uno vacío."""
    return request.session.get(CLAVE_SESION, {})


def guardar(request, carrito):
    """Guarda el carrito en la sesión."""
    request.session[CLAVE_SESION] = carrito
    request.session.modified = True


def cantidad_de(request, producto_id):
    """Consulta cuántas unidades de un producto hay en el carrito."""
    return leer(request).get(str(producto_id), 0)


def agregar(request, producto_id, cantidad=1):
    """Agrega unidades a un producto que ya esté o no en el carrito."""
    carrito = leer(request)

    clave = str(producto_id)

    carrito[clave] = carrito.get(clave, 0) + cantidad

    guardar(request, carrito)


def fijar(request, producto_id, cantidad):
    """Establece una cantidad exacta. Si es cero, elimina el producto."""
    carrito = leer(request)

    clave = str(producto_id)

    if cantidad <= 0:
        carrito.pop(clave, None)
    else:
        carrito[clave] = cantidad

    guardar(request, carrito)


def quitar(request, producto_id):
    """Elimina un producto del carrito."""
    fijar(request, producto_id, 0)


def vaciar(request):
    """Elimina todos los productos del carrito."""
    guardar(request, {})


def cantidad_total(request):
    """Suma todas las unidades que hay en el carrito."""
    return sum(leer(request).values())


def detallar(request):
    """
    Obtiene los productos desde la base de datos
    y calcula sus subtotales y el total general.
    """
    carrito = leer(request)

    ids = [int(clave) for clave in carrito]

    productos = Producto.objects.filter(id__in=ids)

    items = []
    total = Decimal("0")

    for producto in productos:
        cantidad = carrito[str(producto.id)]

        subtotal = producto.precio * cantidad

        items.append({
            "producto": producto,
            "cantidad": cantidad,
            "subtotal": subtotal
        })

        total += subtotal

    return items, total


def entero(valor, defecto=1):
    """
    Convierte un valor a entero.
    Si no puede convertirlo, devuelve el valor por defecto.
    """
    try:
        return int(valor)
    except (TypeError, ValueError):
        return defecto
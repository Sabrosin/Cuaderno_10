from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from app_catalogo.models import Producto
from app_usuarios.models import Perfil

from . import carrito
from .models import DetallePedido, Pedido
from app_usuarios.permisos import es_administrador


def ver_carrito(request):
    """Muestra los productos que tiene el visitante en su carrito."""
    items, total = carrito.detallar(request)

    return render(
        request,
        "app_pedidos/carrito.html",
        {
            "items": items,
            "total": total
        }
    )


@require_POST
def agregar_al_carrito(request, id):
    """Agrega un producto al carrito validando su inventario."""

    producto = get_object_or_404(
        Producto,
        id=id,
        disponible=True
    )

    cantidad = max(
        1,
        carrito.entero(request.POST.get("cantidad"), 1)
    )

    ya_en_carrito = carrito.cantidad_de(
        request,
        producto.id
    )

    if ya_en_carrito + cantidad > producto.stock:

        disponibles = max(
            0,
            producto.stock - ya_en_carrito
        )

        messages.error(
            request,
            f"No hay suficiente inventario de «{producto.nombre}». "
            f"Puede agregar hasta {disponibles} unidad(es) más."
        )

        return redirect("detalle_producto", id=producto.id)

    carrito.agregar(
        request,
        producto.id,
        cantidad
    )

    messages.success(
        request,
        f"«{producto.nombre}» se agregó al carrito."
    )

    return redirect("ver_carrito")


@require_POST
def actualizar_carrito(request, id):
    """Actualiza la cantidad de un producto."""

    producto = get_object_or_404(
        Producto,
        id=id
    )

    cantidad = carrito.entero(
        request.POST.get("cantidad"),
        1
    )

    if cantidad > producto.stock:

        messages.error(
            request,
            f"Solo hay {producto.stock} unidad(es) de «{producto.nombre}»."
        )

    else:

        carrito.fijar(
            request,
            producto.id,
            cantidad
        )

        messages.info(
            request,
            "Carrito actualizado."
        )

    return redirect("ver_carrito")


@require_POST
def quitar_del_carrito(request, id):
    """Retira un producto del carrito."""

    carrito.quitar(request, id)

    messages.info(
        request,
        "Producto retirado del carrito."
    )

    return redirect("ver_carrito")


@require_POST
def vaciar_carrito(request):
    """Vacía completamente el carrito."""

    carrito.vaciar(request)

    messages.info(
        request,
        "Su carrito quedó vacío."
    )

    return redirect("ver_carrito")

@login_required
def confirmar_pedido(request):

    # Recuperamos los productos y el total del carrito.
    items, total = carrito.detallar(request)

    # No permitimos confirmar un carrito vacío.
    if not items:
        messages.warning(
            request,
            "Su carrito está vacío. Agregue productos antes de confirmar."
        )

        return redirect("lista_productos")

    # Buscamos los datos del perfil del cliente.
    perfil = Perfil.objects.filter(
        usuario=request.user
    ).first()

    # Valores iniciales del formulario.
    datos = {
        "direccion_entrega": perfil.direccion if perfil else "",
        "metodo_pago": "CONTRAENTREGA",
        "notas": "",
    }

    errores = []

    # Comprobamos si el formulario fue enviado.
    if request.method == "POST":

        datos = {
            "direccion_entrega": request.POST.get(
                "direccion_entrega", ""
            ).strip(),

            "metodo_pago": request.POST.get(
                "metodo_pago", ""
            ),

            "notas": request.POST.get(
                "notas", ""
            ).strip(),
        }

        # Recuperamos los métodos de pago permitidos.
        metodos_validos = [
            codigo for codigo, nombre in Pedido.METODOS_PAGO
        ]

        # Validamos la dirección.
        if not datos["direccion_entrega"]:
            errores.append(
                "La dirección de entrega es obligatoria."
            )

        # Validamos el método de pago.
        if datos["metodo_pago"] not in metodos_validos:
            errores.append(
                "Seleccione un método de pago válido."
            )

        # Volvemos a comprobar el inventario.
        for item in items:

            producto = item["producto"]

            if not producto.disponible:

                errores.append(
                    f"«{producto.nombre}» ya no está disponible."
                )

            elif item["cantidad"] > producto.stock:

                errores.append(
                    f"Solo quedan {producto.stock} "
                    f"unidad(es) de «{producto.nombre}»."
                )

        # Si no existen errores, registramos el pedido.
        if not errores:

            with transaction.atomic():

                pedido = Pedido.objects.create(
                    cliente=request.user,
                    direccion_entrega=datos["direccion_entrega"],
                    metodo_pago=datos["metodo_pago"],
                    notas=datos["notas"],
                    total=total,
                )

                # Registramos cada producto del pedido.
                for item in items:

                    producto = item["producto"]

                    DetallePedido.objects.create(
                        pedido=pedido,
                        producto=producto,
                        nombre_producto=producto.nombre,
                        precio_unitario=producto.precio,
                        cantidad=item["cantidad"],
                    )

                    # Descontamos las unidades del inventario.
                    producto.stock -= item["cantidad"]

                    producto.save(
                        update_fields=["stock"]
                    )

            # El carrito se vacía después de guardar la compra.
            carrito.vaciar(request)

            messages.success(
                request,
                f"¡Gracias por su compra! "
                f"Su pedido #{pedido.id} fue registrado."
            )
            
            return redirect(
                "detalle_pedido",
                id=pedido.id
            )
            
            
    # Datos que enviamos a la plantilla.
    contexto = {
        "items": items,
        "total": total,
        "datos": datos,
        "errores": errores,
        "metodos_pago": Pedido.METODOS_PAGO,
    }

    return render(
        request,
        "app_pedidos/confirmar.html",
        contexto
    )
    
    
@login_required
def mis_pedidos(request):

    pedidos = Pedido.objects.filter(
        cliente=request.user
    ).order_by("-creado_en")

    return render(
        request,
        "app_pedidos/mis_pedidos.html",
        {"pedidos": pedidos}
    )
    
    
@login_required
def detalle_pedido(request, id):

    if es_administrador(request.user):

        pedido = get_object_or_404(
            Pedido,
            id=id
        )

    else:

        pedido = get_object_or_404(
            Pedido,
            id=id,
            cliente=request.user
        )

    return render(
        request,
        "app_pedidos/pedido_detalle.html",
        {"pedido": pedido}
    )
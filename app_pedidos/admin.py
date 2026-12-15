
from django.contrib import admin

from .models import DetallePedido, Pedido


# Permite mostrar los productos que forman parte de cada pedido.
class DetallePedidoInline(admin.TabularInline):

    # Indica qué modelo contiene los detalles del pedido.
    model = DetallePedido

    # Evita mostrar filas vacías para agregar nuevos detalles.
    extra = 0

    # Impide modificar los datos históricos de cada producto comprado.
    readonly_fields = (
        "producto",
        "nombre_producto",
        "precio_unitario",
        "cantidad"
    )

    # Impide eliminar líneas del historial de compra desde el pedido.
    can_delete = False


# Configura el listado y la administración general de pedidos.
class PedidoAdmin(admin.ModelAdmin):

    # Define las columnas visibles en el listado de pedidos.
    list_display = (
        "id",
        "cliente",
        "creado_en",
        "metodo_pago",
        "total",
        "estado"
    )

    # Permite filtrar pedidos por estado y método de pago.
    list_filter = ("estado", "metodo_pago")

    # Permite buscar pedidos por número, cliente o dirección.
    search_fields = (
        "id",
        "cliente__username",
        "direccion_entrega"
    )

    # Permite cambiar el estado del pedido desde el listado.
    list_editable = ("estado",)

    # Impide modificar manualmente el total del pedido.
    readonly_fields = ("total",)

    # Incorpora los detalles de los productos dentro del pedido.
    inlines = [DetallePedidoInline]


# Registra el modelo Pedido con su configuración personalizada.
admin.site.register(Pedido, PedidoAdmin)

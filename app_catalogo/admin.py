
from django.contrib import admin
from django.utils.html import format_html

from .models import Categoria, Producto, Servicio


# Configura cómo se muestran y buscan las categorías en el administrador.
class CategoriaAdmin(admin.ModelAdmin):

    # Define las columnas visibles en el listado de categorías.
    list_display = ("nombre", "descripcion")

    # Permite buscar categorías por su nombre.
    search_fields = ("nombre",)


# Configura la administración de productos y el control del inventario.
class ProductoAdmin(admin.ModelAdmin):

    # Define las columnas que aparecerán en el listado de productos.
    list_display = (
        "nombre",
        "categoria",
        "precio",
        "stock",
        "alerta_stock",
        "disponible"
    )

    # Agrega filtros laterales para clasificar los productos.
    list_filter = ("categoria", "disponible")

    # Permite buscar productos por nombre o categoría.
    search_fields = ("nombre", "categoria__nombre")

    # Permite editar estos campos directamente desde el listado.
    list_editable = ("precio", "stock", "disponible")

    # Ordena los productos alfabéticamente por nombre.
    ordering = ("nombre",)

    # Crea una columna calculada que informa el estado del inventario.
    @admin.display(
        description="Estado del inventario",
        ordering="stock"
    )
    def alerta_stock(self, obj):

        # Informa cuando el producto no tiene unidades disponibles.
        if obj.stock == 0:
            return format_html(
                '<span style="color: #b02a37; font-weight: bold;">{}</span>',
                "Agotado"
            )

        # Advierte cuando quedan menos de cinco unidades.
        if obj.stock < 5:
            return format_html(
                '<span style="color: #b45309; font-weight: bold;">¡Bajo stock! ({})</span>',
                obj.stock
            )

        # Indica que el inventario tiene suficientes unidades.
        return "Suficiente"


# Configura la administración de los servicios ofrecidos.
class ServicioAdmin(admin.ModelAdmin):

    # Define las columnas que aparecerán en el listado.
    list_display = (
        "nombre",
        "tipo",
        "precio",
        "duracion_minutos",
        "activo"
    )

    # Permite filtrar servicios por tipo y estado.
    list_filter = ("tipo", "activo")

    # Permite buscar servicios por nombre.
    search_fields = ("nombre",)

    # Permite modificar rápidamente el precio y la disponibilidad.
    list_editable = ("precio", "activo")


# Registra los modelos utilizando sus respectivas configuraciones.
admin.site.register(Categoria, CategoriaAdmin)
admin.site.register(Producto, ProductoAdmin)
admin.site.register(Servicio, ServicioAdmin)

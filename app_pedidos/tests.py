# Importa User para crear los clientes que utilizarán las pruebas.
from django.contrib.auth.models import User

# TestCase permite ejecutar pruebas con Django utilizando
# una base de datos temporal.
from django.test import TestCase

# reverse permite obtener las direcciones de las vistas por su nombre.
from django.urls import reverse

# Importa los modelos necesarios para crear los productos y sus categorías.
from app_catalogo.models import Categoria, Producto

# Importa el modelo Pedido para consultar los pedidos creados.
from .models import Pedido


# Clase base que prepara los datos comunes para las pruebas
# del carrito y del proceso de compra.
class BasePedidosTests(TestCase):

    # Se ejecuta antes de cada prueba que utilice esta clase.
    def setUp(self):

        # Crea una categoría a la que pertenecerán los productos.
        categoria = Categoria.objects.create(
            nombre="Alimento"
        )

        # Crea un producto con cinco unidades disponibles.
        self.concentrado = Producto.objects.create(
            nombre="Concentrado",
            categoria=categoria,
            precio=100000,
            stock=5
        )

        # Crea otro producto con solamente dos unidades disponibles.
        self.snack = Producto.objects.create(
            nombre="Snack",
            categoria=categoria,
            precio=20000,
            stock=2
        )

        # Crea el primer cliente.
        self.usuario = User.objects.create_user(
            "ana",
            "ana@correo.example",
            "ClaveSegura#2026"
        )

        # Crea el segundo cliente.
        # Se utiliza para comprobar que un cliente no pueda
        # consultar los pedidos de otra persona.
        self.otro = User.objects.create_user(
            "pedro",
            "pedro@correo.example",
            "ClaveSegura#2026"
        )

    # Método auxiliar para agregar un producto al carrito.
    # Recibe el producto y la cantidad que se desea agregar.
    def agregar(self, producto, cantidad=1):

        # Simula el envío del formulario para agregar un producto.
        # reverse obtiene la URL usando el nombre de la ruta
        # y el ID del producto.
        return self.client.post(
            reverse("agregar_al_carrito", args=[producto.id]),
            {"cantidad": cantidad}
        )


# Agrupa las pruebas relacionadas con las operaciones del carrito.
class CarritoTests(BasePedidosTests):

    # PRUEBA 1:
    # Comprueba que al agregar un producto al carrito,
    # su ID y cantidad queden almacenados en la sesión.
    def test_agregar_guarda_el_producto_en_la_sesion(self):

        # Agrega dos unidades del producto Concentrado.
        self.agregar(self.concentrado, 2)

        # Comprueba que la sesión tenga el formato esperado.
        # La clave es el ID del producto convertido a texto
        # y el valor es la cantidad agregada.
        self.assertEqual(
            self.client.session["carrito"],
            {str(self.concentrado.id): 2}
        )

    # PRUEBA 2:
    # Comprueba que el sistema rechace agregar una cantidad
    # superior al stock disponible.
    def test_no_se_puede_superar_el_stock(self):

        # El snack tiene solamente dos unidades.
        # Se intenta agregar tres.
        respuesta = self.agregar(self.snack, 3)

        # Comprueba que el sistema redirija al detalle del producto
        # después de rechazar la cantidad solicitada.
        self.assertRedirects(
            respuesta,
            reverse("detalle_producto", args=[self.snack.id])
        )

        # Comprueba que el producto rechazado no se haya guardado
        # dentro de la sesión del carrito.
        self.assertNotIn(
            "carrito",
            self.client.session
        )

    # PRUEBA 3:
    # Comprueba que agregar el mismo producto en varias operaciones
    # no permita superar la cantidad que existe en el inventario.
    def test_sumar_productos_respeta_el_stock(self):

        # Agrega inicialmente las dos unidades disponibles del snack.
        self.agregar(self.snack, 2)

        # Intenta agregar una unidad adicional en otra solicitud.
        self.agregar(self.snack, 1)

        # Comprueba que la cantidad almacenada continúe siendo dos.
        self.assertEqual(
            self.client.session["carrito"][str(self.snack.id)],
            2
        )

    # PRUEBA 4:
    # Comprueba que la acción de agregar productos
    # no pueda realizarse mediante una solicitud GET.
    def test_agregar_requiere_post(self):

        # Intenta acceder a la vista de agregar utilizando GET.
        respuesta = self.client.get(
            reverse("agregar_al_carrito", args=[self.snack.id])
        )

        # Comprueba que el servidor responda con 405.
        # Esto indica que el método GET no está permitido para esa acción.
        self.assertEqual(respuesta.status_code, 405)

    # PRUEBA 5:
    # Comprueba cómo responde el carrito cuando recibe
    # una cantidad que no es numérica.
    def test_cantidad_invalida_se_trata_como_uno(self):

        # Envía el texto "abc" en lugar de una cantidad numérica.
        self.client.post(
            reverse("agregar_al_carrito", args=[self.snack.id]),
            {"cantidad": "abc"}
        )

        # Comprueba que la aplicación haya interpretado
        # la cantidad inválida como una unidad.
        self.assertEqual(
            self.client.session["carrito"],
            {str(self.snack.id): 1}
        )

    # PRUEBA 6:
    # Comprueba que se pueda actualizar la cantidad
    # y posteriormente quitar el producto del carrito.
    def test_actualizar_y_quitar_producto(self):

        # Agrega una unidad del concentrado al carrito.
        self.agregar(self.concentrado, 1)

        # Envía una solicitud POST para cambiar la cantidad a cuatro.
        self.client.post(
            reverse("actualizar_carrito", args=[self.concentrado.id]),
            {"cantidad": 4}
        )

        # Comprueba que la cantidad haya cambiado correctamente.
        self.assertEqual(
            self.client.session["carrito"][str(self.concentrado.id)],
            4
        )

        # Envía una solicitud POST para quitar el producto.
        self.client.post(
            reverse("quitar_del_carrito", args=[self.concentrado.id])
        )

        # Comprueba que el carrito esté vacío.
        self.assertEqual(
            self.client.session["carrito"],
            {}
        )

    # PRUEBA 7:
    # Comprueba que el carrito calcule y muestre
    # correctamente el valor total de los productos.
    def test_pagina_del_carrito_muestra_total(self):

        # Agrega dos concentrados y un snack.
        self.agregar(self.concentrado, 2)
        self.agregar(self.snack, 1)

        # Consulta la página del carrito.
        respuesta = self.client.get(
            reverse("ver_carrito")
        )

        # Comprueba el total:
        # 2 x 100.000 = 200.000.
        # 1 x 20.000 = 20.000.
        # Total = 220.000.
        self.assertContains(respuesta, "$220.000")

    # PRUEBA 8:
    # Comprueba que el contador del menú muestre
    # la cantidad total de unidades del carrito.
    def test_contador_del_menu_cuenta_unidades(self):

        # Agrega dos unidades del concentrado.
        self.agregar(self.concentrado, 2)

        # Consulta la página del carrito.
        respuesta = self.client.get(
            reverse("ver_carrito")
        )

        # response.context permite consultar las variables
        # que la vista envió a la plantilla.
        # Comprueba que carrito_cantidad tenga el valor dos.
        self.assertEqual(
            respuesta.context["carrito_cantidad"],
            2
        )

    # PRUEBA 9:
    # Comprueba que la opción de vaciar el carrito
    # elimine todos los productos almacenados en la sesión.
    def test_vaciar_carrito(self):

        # Agrega dos unidades del concentrado.
        self.agregar(self.concentrado, 2)

        # Envía una solicitud POST para vaciar el carrito.
        self.client.post(
            reverse("vaciar_carrito")
        )

        # Comprueba que la sesión tenga un carrito vacío.
        self.assertEqual(
            self.client.session["carrito"],
            {}
        )


# Agrupa las pruebas relacionadas con la confirmación de compras
# y el registro de pedidos.
class PedidoTests(BasePedidosTests):

    # Diccionario con datos de entrega válidos.
    # Se reutiliza para evitar repetir la misma información
    # en todas las pruebas que necesitan confirmar un pedido.
    DATOS_ENTREGA = {
        "direccion_entrega": "Carrera 100 # 14-20",
        "metodo_pago": "CONTRAENTREGA",
        "notas": ""
    }

    # PRUEBA 10:
    # Comprueba que un visitante tenga que iniciar sesión
    # antes de acceder a la confirmación de un pedido.
    def test_confirmar_exige_iniciar_sesion(self):

        # Intenta abrir la página de confirmación sin autenticarse.
        respuesta = self.client.get(
            reverse("confirmar_pedido")
        )

        # Comprueba que se produzca una redirección.
        self.assertEqual(respuesta.status_code, 302)

        # Comprueba que la dirección de redirección incluya el login.
        self.assertIn(reverse("login"), respuesta.url)

    # PRUEBA 11:
    # Comprueba que el sistema no permita confirmar
    # una compra cuando el carrito está vacío.
    def test_carrito_vacio_no_permite_confirmar(self):

        # Inicia sesión con Ana.
        self.client.force_login(self.usuario)

        # Intenta acceder a la confirmación sin haber agregado productos.
        respuesta = self.client.get(
            reverse("confirmar_pedido")
        )

        # Comprueba que el sistema redirija al catálogo.
        self.assertRedirects(
            respuesta,
            reverse("lista_productos")
        )

    # PRUEBA 12:
    # Comprueba el proceso completo de una compra exitosa:
    # crear el pedido, guardar sus detalles, calcular el total,
    # descontar el inventario y vaciar el carrito.
    def test_pedido_exitoso_guarda_detalles_y_descuenta_stock(self):

        # Inicia sesión con Ana.
        self.client.force_login(self.usuario)

        # Agrega dos concentrados y un snack al carrito.
        self.agregar(self.concentrado, 2)
        self.agregar(self.snack, 1)

        # Envía los datos válidos de entrega para confirmar la compra.
        respuesta = self.client.post(
            reverse("confirmar_pedido"),
            self.DATOS_ENTREGA
        )

        # Busca el pedido que se acaba de crear.
        pedido = Pedido.objects.get()

        # Comprueba que después de comprar se redirija
        # al comprobante del pedido creado.
        self.assertRedirects(
            respuesta,
            reverse("detalle_pedido", args=[pedido.id])
        )

        # Comprueba que el pedido pertenezca a Ana.
        self.assertEqual(pedido.cliente, self.usuario)

        # Comprueba el cálculo del total:
        # 2 concentrados x 100.000 = 200.000.
        # 1 snack x 20.000 = 20.000.
        # Total de la compra = 220.000.
        self.assertEqual(pedido.total, 220000)

        # Comprueba que se hayan guardado dos detalles:
        # uno correspondiente al concentrado y otro al snack.
        self.assertEqual(pedido.detalles.count(), 2)

        # Actualiza los productos con los valores que quedaron guardados
        # en la base de datos después de confirmar la compra.
        self.concentrado.refresh_from_db()
        self.snack.refresh_from_db()

        # El concentrado tenía cinco unidades y se compraron dos.
        # Deben quedar tres.
        self.assertEqual(self.concentrado.stock, 3)

        # El snack tenía dos unidades y se compró una.
        # Debe quedar una.
        self.assertEqual(self.snack.stock, 1)

        # Comprueba que, al confirmar la compra,
        # el carrito haya quedado vacío.
        self.assertEqual(
            self.client.session["carrito"],
            {}
        )

    # PRUEBA 13:
    # Comprueba que el precio histórico de un producto
    # se conserve aunque posteriormente cambie su precio en el catálogo.
    def test_precio_queda_guardado_en_el_detalle(self):

        # Inicia sesión con Ana.
        self.client.force_login(self.usuario)

        # Agrega una unidad del concentrado al carrito.
        self.agregar(self.concentrado, 1)

        # Confirma el pedido con el precio original del producto.
        self.client.post(
            reverse("confirmar_pedido"),
            self.DATOS_ENTREGA
        )

        # Modifica el precio actual del concentrado en el catálogo.
        # El nuevo precio será 999.999.
        self.concentrado.precio = 999999
        self.concentrado.save()

        # Consulta el detalle del pedido que se creó anteriormente.
        detalle = Pedido.objects.get().detalles.get()

        # Comprueba que el detalle conserve el precio original de 100.000,
        # y no el precio nuevo de 999.999.
        self.assertEqual(
            detalle.precio_unitario,
            100000
        )

    # PRUEBA 14:
    # Comprueba que la dirección de entrega sea obligatoria
    # antes de poder crear un pedido.
    def test_direccion_obligatoria(self):

        # Inicia sesión con Ana.
        self.client.force_login(self.usuario)

        # Agrega un producto al carrito.
        self.agregar(self.concentrado, 1)

        # Crea una copia de los datos de entrega válidos,
        # pero reemplaza la dirección por una cadena vacía.
        datos = {
            **self.DATOS_ENTREGA,
            "direccion_entrega": ""
        }

        # Intenta confirmar la compra sin dirección.
        respuesta = self.client.post(
            reverse("confirmar_pedido"),
            datos
        )

        # Comprueba que el sistema informe que falta la dirección.
        self.assertContains(
            respuesta,
            "La dirección de entrega es obligatoria."
        )

        # Comprueba que no se haya creado ningún pedido.
        self.assertEqual(Pedido.objects.count(), 0)

    # PRUEBA 15:
    # Comprueba que el inventario se vuelva a verificar
    # al confirmar el pedido y no se utilicen cantidades desactualizadas.
    def test_stock_insuficiente_impide_crear_pedido(self):

        # Inicia sesión con Ana.
        self.client.force_login(self.usuario)

        # Agrega las dos unidades disponibles del snack al carrito.
        self.agregar(self.snack, 2)

        # Simula que otro cliente compró una unidad mientras Ana
        # todavía tenía el producto en su carrito.
        # El inventario ahora solamente tiene una unidad.
        self.snack.stock = 1
        self.snack.save()

        # Ana intenta confirmar la compra de las dos unidades.
        respuesta = self.client.post(
            reverse("confirmar_pedido"),
            self.DATOS_ENTREGA
        )

        # Comprueba que el sistema informe que solamente queda una unidad.
        self.assertContains(
            respuesta,
            "Solo quedan 1 unidad(es)"
        )

        # Comprueba que el pedido no se haya creado.
        self.assertEqual(Pedido.objects.count(), 0)

        # Vuelve a consultar el producto desde la base de datos.
        self.snack.refresh_from_db()

        # Comprueba que el stock continúe siendo una unidad.
        # La compra rechazada no debe descontar inventario.
        self.assertEqual(self.snack.stock, 1)

    # PRUEBA 16:
    # Comprueba que un cliente no pueda consultar el comprobante
    # de un pedido que pertenece a otra persona.
    def test_cliente_no_puede_ver_pedido_de_otro(self):

        # Ana inicia sesión.
        self.client.force_login(self.usuario)

        # Agrega un concentrado al carrito.
        self.agregar(self.concentrado, 1)

        # Confirma la compra.
        self.client.post(
            reverse("confirmar_pedido"),
            self.DATOS_ENTREGA
        )

        # Obtiene el pedido creado por Ana.
        pedido = Pedido.objects.get()

        # Cambia la sesión para que ahora actúe Pedro.
        self.client.force_login(self.otro)

        # Pedro intenta consultar el comprobante de Ana.
        respuesta = self.client.get(
            reverse("detalle_pedido", args=[pedido.id])
        )

        # Comprueba que el sistema responda con 404.
        # La vista no debe entregar información de pedidos ajenos.
        self.assertEqual(respuesta.status_code, 404)
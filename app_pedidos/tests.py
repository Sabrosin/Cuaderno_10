
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from app_catalogo.models import Categoria, Producto

from .models import Pedido


# Prepara los datos que utilizarán las pruebas del carrito y los pedidos.
class BasePedidosTests(TestCase):

    def setUp(self):

        # Crea una categoría para los productos de prueba.
        categoria = Categoria.objects.create(
            nombre="Alimento"
        )

        # Crea dos productos con inventarios diferentes.
        self.concentrado = Producto.objects.create(
            nombre="Concentrado",
            categoria=categoria,
            precio=100000,
            stock=5
        )

        self.snack = Producto.objects.create(
            nombre="Snack",
            categoria=categoria,
            precio=20000,
            stock=2
        )

        # Crea dos clientes para verificar los permisos entre usuarios.
        self.usuario = User.objects.create_user(
            "ana",
            "ana@correo.example",
            "ClaveSegura#2026"
        )

        self.otro = User.objects.create_user(
            "pedro",
            "pedro@correo.example",
            "ClaveSegura#2026"
        )

    def agregar(self, producto, cantidad=1):

        # Simula el envío del formulario para añadir un producto al carrito.
        return self.client.post(
            reverse("agregar_al_carrito", args=[producto.id]),
            {"cantidad": cantidad}
        )


# Comprueba las operaciones del carrito de compras.
class CarritoTests(BasePedidosTests):

    def test_agregar_guarda_el_producto_en_la_sesion(self):

        self.agregar(self.concentrado, 2)

        # Comprueba que el producto y la cantidad se guardaron en la sesión.
        self.assertEqual(
            self.client.session["carrito"],
            {str(self.concentrado.id): 2}
        )

    def test_no_se_puede_superar_el_stock(self):

        # Intenta agregar tres unidades cuando solo existen dos.
        respuesta = self.agregar(self.snack, 3)

        self.assertRedirects(
            respuesta,
            reverse("detalle_producto", args=[self.snack.id])
        )

        # Comprueba que el producto rechazado no quedó en el carrito.
        self.assertNotIn(
            "carrito",
            self.client.session
        )

    def test_sumar_productos_respeta_el_stock(self):

        # Primero agrega las dos unidades disponibles.
        self.agregar(self.snack, 2)

        # Intenta agregar una unidad adicional.
        self.agregar(self.snack, 1)

        # La cantidad debe permanecer en dos.
        self.assertEqual(
            self.client.session["carrito"][str(self.snack.id)],
            2
        )

    def test_agregar_requiere_post(self):

        respuesta = self.client.get(
            reverse("agregar_al_carrito", args=[self.snack.id])
        )

        self.assertEqual(respuesta.status_code, 405)

    def test_cantidad_invalida_se_trata_como_uno(self):

        # Envía una cantidad que no es un número.
        self.client.post(
            reverse("agregar_al_carrito", args=[self.snack.id]),
            {"cantidad": "abc"}
        )

        self.assertEqual(
            self.client.session["carrito"],
            {str(self.snack.id): 1}
        )

    def test_actualizar_y_quitar_producto(self):

        self.agregar(self.concentrado, 1)

        # Actualiza la cantidad del producto.
        self.client.post(
            reverse("actualizar_carrito", args=[self.concentrado.id]),
            {"cantidad": 4}
        )

        self.assertEqual(
            self.client.session["carrito"][str(self.concentrado.id)],
            4
        )

        # Elimina el producto del carrito.
        self.client.post(
            reverse("quitar_del_carrito", args=[self.concentrado.id])
        )

        self.assertEqual(
            self.client.session["carrito"],
            {}
        )

    def test_pagina_del_carrito_muestra_total(self):

        self.agregar(self.concentrado, 2)
        self.agregar(self.snack, 1)

        respuesta = self.client.get(
            reverse("ver_carrito")
        )

        # 2 concentrados de 100.000 y 1 snack de 20.000.
        self.assertContains(respuesta, "$220.000")

    def test_contador_del_menu_cuenta_unidades(self):

        self.agregar(self.concentrado, 2)

        respuesta = self.client.get(
            reverse("ver_carrito")
        )

        self.assertEqual(
            respuesta.context["carrito_cantidad"],
            2
        )

    def test_vaciar_carrito(self):

        self.agregar(self.concentrado, 2)

        self.client.post(
            reverse("vaciar_carrito")
        )

        self.assertEqual(
            self.client.session["carrito"],
            {}
        )


# Comprueba el proceso de confirmación y registro de pedidos.
class PedidoTests(BasePedidosTests):

    # Datos de entrega válidos para reutilizarlos en las pruebas.
    DATOS_ENTREGA = {
        "direccion_entrega": "Carrera 100 # 14-20",
        "metodo_pago": "CONTRAENTREGA",
        "notas": ""
    }

    def test_confirmar_exige_iniciar_sesion(self):

        respuesta = self.client.get(
            reverse("confirmar_pedido")
        )

        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("login"), respuesta.url)

    def test_carrito_vacio_no_permite_confirmar(self):

        self.client.force_login(self.usuario)

        respuesta = self.client.get(
            reverse("confirmar_pedido")
        )

        self.assertRedirects(
            respuesta,
            reverse("lista_productos")
        )

    def test_pedido_exitoso_guarda_detalles_y_descuenta_stock(self):

        self.client.force_login(self.usuario)

        # Agrega dos productos diferentes al carrito.
        self.agregar(self.concentrado, 2)
        self.agregar(self.snack, 1)

        # Envía los datos para confirmar la compra.
        respuesta = self.client.post(
            reverse("confirmar_pedido"),
            self.DATOS_ENTREGA
        )

        pedido = Pedido.objects.get()

        self.assertRedirects(
            respuesta,
            reverse("detalle_pedido", args=[pedido.id])
        )

        # Comprueba el cliente y el total del pedido.
        self.assertEqual(pedido.cliente, self.usuario)
        self.assertEqual(pedido.total, 220000)

        # Comprueba que se guardaron dos líneas de detalle.
        self.assertEqual(pedido.detalles.count(), 2)

        # Actualiza los productos desde la base de datos.
        self.concentrado.refresh_from_db()
        self.snack.refresh_from_db()

        # Comprueba que el inventario disminuyó correctamente.
        self.assertEqual(self.concentrado.stock, 3)
        self.assertEqual(self.snack.stock, 1)

        # Comprueba que el carrito quedó vacío.
        self.assertEqual(
            self.client.session["carrito"],
            {}
        )

    def test_precio_queda_guardado_en_el_detalle(self):

        self.client.force_login(self.usuario)
        self.agregar(self.concentrado, 1)

        self.client.post(
            reverse("confirmar_pedido"),
            self.DATOS_ENTREGA
        )

        # Cambia el precio actual del producto después de la compra.
        self.concentrado.precio = 999999
        self.concentrado.save()

        # El precio histórico del pedido debe permanecer igual.
        detalle = Pedido.objects.get().detalles.get()

        self.assertEqual(
            detalle.precio_unitario,
            100000
        )

    def test_direccion_obligatoria(self):

        self.client.force_login(self.usuario)
        self.agregar(self.concentrado, 1)

        # Intenta confirmar el pedido sin dirección.
        datos = {
            **self.DATOS_ENTREGA,
            "direccion_entrega": ""
        }

        respuesta = self.client.post(
            reverse("confirmar_pedido"),
            datos
        )

        self.assertContains(
            respuesta,
            "La dirección de entrega es obligatoria."
        )

        self.assertEqual(Pedido.objects.count(), 0)

    def test_stock_insuficiente_impide_crear_pedido(self):

        self.client.force_login(self.usuario)

        # El cliente agrega dos unidades al carrito.
        self.agregar(self.snack, 2)

        # Simula que otra compra redujo el inventario a una unidad.
        self.snack.stock = 1
        self.snack.save()

        respuesta = self.client.post(
            reverse("confirmar_pedido"),
            self.DATOS_ENTREGA
        )

        self.assertContains(
            respuesta,
            "Solo quedan 1 unidad(es)"
        )

        # Comprueba que no se haya creado el pedido.
        self.assertEqual(Pedido.objects.count(), 0)

        self.snack.refresh_from_db()
        self.assertEqual(self.snack.stock, 1)

    def test_cliente_no_puede_ver_pedido_de_otro(self):

        # Primer cliente realiza una compra.
        self.client.force_login(self.usuario)
        self.agregar(self.concentrado, 1)

        self.client.post(
            reverse("confirmar_pedido"),
            self.DATOS_ENTREGA
        )

        pedido = Pedido.objects.get()

        # Otro cliente intenta consultar el comprobante.
        self.client.force_login(self.otro)

        respuesta = self.client.get(
            reverse("detalle_pedido", args=[pedido.id])
        )

        self.assertEqual(respuesta.status_code, 404)

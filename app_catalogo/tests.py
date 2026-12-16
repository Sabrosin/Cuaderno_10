
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Categoria, Producto, Servicio


# Comprueba el funcionamiento del catálogo de productos.
class CatalogoTests(TestCase):

    def setUp(self):

        # Crea dos categorías para utilizar en los filtros.
        self.alimento = Categoria.objects.create(
            nombre="Alimento"
        )

        self.juguetes = Categoria.objects.create(
            nombre="Juguetes"
        )

        # Crea dos productos disponibles.
        Producto.objects.create(
            nombre="Concentrado adulto",
            categoria=self.alimento,
            precio=100000,
            stock=10
        )

        Producto.objects.create(
            nombre="Pelota de caucho",
            categoria=self.juguetes,
            precio=15000,
            stock=5
        )

        # Crea un producto que no debe aparecer en el catálogo público.
        Producto.objects.create(
            nombre="Producto oculto",
            categoria=self.juguetes,
            precio=9000,
            stock=5,
            disponible=False
        )

    def test_lista_muestra_solo_productos_disponibles(self):

        respuesta = self.client.get(
            reverse("lista_productos")
        )

        self.assertContains(respuesta, "Concentrado adulto")
        self.assertContains(respuesta, "Pelota de caucho")
        self.assertNotContains(respuesta, "Producto oculto")

    def test_filtro_por_categoria(self):

        # Filtra el catálogo por la categoría de juguetes.
        respuesta = self.client.get(
            reverse("lista_productos"),
            {"categoria": self.juguetes.id}
        )

        self.assertContains(respuesta, "Pelota de caucho")
        self.assertNotContains(respuesta, "Concentrado adulto")

    def test_busqueda_por_nombre(self):

        # Busca productos que contengan la palabra concentrado.
        respuesta = self.client.get(
            reverse("lista_productos"),
            {"q": "concentr"}
        )

        self.assertContains(respuesta, "Concentrado adulto")
        self.assertNotContains(respuesta, "Pelota de caucho")

    def test_detalle_de_producto_existente(self):

        producto = Producto.objects.get(
            nombre="Concentrado adulto"
        )

        respuesta = self.client.get(
            reverse("detalle_producto", args=[producto.id])
        )

        self.assertEqual(respuesta.status_code, 200)

    def test_detalle_de_producto_inexistente_da_404(self):

        # Intenta consultar un producto que no existe.
        respuesta = self.client.get(
            reverse("detalle_producto", args=[9999])
        )

        self.assertEqual(respuesta.status_code, 404)

    def test_detalle_de_producto_no_disponible_da_404(self):

        producto = Producto.objects.get(
            nombre="Producto oculto"
        )

        respuesta = self.client.get(
            reverse("detalle_producto", args=[producto.id])
        )

        self.assertEqual(respuesta.status_code, 404)


# Comprueba que los datos de ejemplo se puedan cargar sin duplicarlos.
class InicializarTests(TestCase):

    def test_cargar_datos_dos_veces_no_duplica(self):

        # Crea un superusuario para acceder a la funcionalidad.
        administrador = User.objects.create_superuser(
            username="root",
            email="root@correo.example",
            password="ClaveSegura#2026"
        )

        self.client.force_login(administrador)

        # Ejecuta dos veces la carga de datos de ejemplo.
        self.client.get(reverse("inicializar"))
        self.client.get(reverse("inicializar"))

        # Comprueba que la cantidad de registros no se haya duplicado.
        self.assertEqual(Categoria.objects.count(), 4)
        self.assertEqual(Producto.objects.count(), 12)
        self.assertEqual(Servicio.objects.count(), 5)

    def test_visitante_anonimo_es_enviado_al_login(self):

        # Un visitante sin sesión intenta cargar los datos.
        respuesta = self.client.get(
            reverse("inicializar")
        )

        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("login"), respuesta.url)

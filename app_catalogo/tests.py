# Importa User para crear un usuario administrador de prueba.
from django.contrib.auth.models import User

# TestCase permite crear y ejecutar pruebas con una base de datos temporal.
from django.test import TestCase

# reverse permite obtener las direcciones mediante el nombre de cada ruta.
from django.urls import reverse

# Importa los modelos utilizados por el catálogo.
from .models import Categoria, Producto, Servicio


# Agrupa las pruebas relacionadas con los productos del catálogo.
class CatalogoTests(TestCase):

    # Prepara los datos de prueba antes de ejecutar cada método de esta clase.
    def setUp(self):

        # Crea una categoría de alimentos.
        self.alimento = Categoria.objects.create(
            nombre="Alimento"
        )

        # Crea una categoría de juguetes.
        self.juguetes = Categoria.objects.create(
            nombre="Juguetes"
        )

        # Crea un producto disponible de la categoría Alimento.
        Producto.objects.create(
            nombre="Concentrado adulto",
            categoria=self.alimento,
            precio=100000,
            stock=10
        )

        # Crea un producto disponible de la categoría Juguetes.
        Producto.objects.create(
            nombre="Pelota de caucho",
            categoria=self.juguetes,
            precio=15000,
            stock=5
        )

        # Crea un producto que existe en la base de datos,
        # pero que no está disponible para la venta.
        # Este producto se utiliza para comprobar que no aparezca
        # en el catálogo público.
        Producto.objects.create(
            nombre="Producto oculto",
            categoria=self.juguetes,
            precio=9000,
            stock=5,
            disponible=False
        )

    # PRUEBA 1:
    # Comprueba que el catálogo público solamente muestre
    # los productos que están disponibles.
    def test_lista_muestra_solo_productos_disponibles(self):

        # Simula que una persona visita el listado de productos.
        respuesta = self.client.get(
            reverse("lista_productos")
        )

        # Comprueba que el concentrado esté visible.
        self.assertContains(respuesta, "Concentrado adulto")

        # Comprueba que la pelota esté visible.
        self.assertContains(respuesta, "Pelota de caucho")

        # Comprueba que el producto marcado como no disponible
        # no aparezca en la página.
        self.assertNotContains(respuesta, "Producto oculto")

    # PRUEBA 2:
    # Comprueba que el filtro por categoría muestre solamente
    # los productos pertenecientes a la categoría seleccionada.
    def test_filtro_por_categoria(self):

        # Envía una solicitud GET al catálogo.
        # categoria contiene el ID de la categoría Juguetes.
        respuesta = self.client.get(
            reverse("lista_productos"),
            {"categoria": self.juguetes.id}
        )

        # Comprueba que aparezca el producto de Juguetes.
        self.assertContains(respuesta, "Pelota de caucho")

        # Comprueba que no aparezca el producto de Alimento.
        self.assertNotContains(respuesta, "Concentrado adulto")

    # PRUEBA 3:
    # Comprueba que la búsqueda por nombre encuentre
    # los productos que coinciden con el texto enviado.
    def test_busqueda_por_nombre(self):

        # Envía una búsqueda con el texto "concentr".
        # El parámetro q contiene el término que se desea buscar.
        respuesta = self.client.get(
            reverse("lista_productos"),
            {"q": "concentr"}
        )

        # Comprueba que aparezca el concentrado.
        self.assertContains(respuesta, "Concentrado adulto")

        # Comprueba que no aparezca un producto que no coincide
        # con el término de búsqueda.
        self.assertNotContains(respuesta, "Pelota de caucho")

    # PRUEBA 4:
    # Comprueba que un producto existente tenga acceso
    # a su página de detalle.
    def test_detalle_de_producto_existente(self):

        # Busca el producto por su nombre en la base de datos temporal.
        producto = Producto.objects.get(
            nombre="Concentrado adulto"
        )

        # Visita la página de detalle utilizando el ID del producto.
        respuesta = self.client.get(
            reverse("detalle_producto", args=[producto.id])
        )

        # Comprueba que el servidor responda con 200.
        # Esto significa que la solicitud se atendió correctamente.
        self.assertEqual(respuesta.status_code, 200)

    # PRUEBA 5:
    # Comprueba que el sistema responda con 404
    # cuando se solicita un producto que no existe.
    def test_detalle_de_producto_inexistente_da_404(self):

        # Intenta consultar un producto con el ID 9999.
        # Este ID no corresponde a ningún producto creado en setUp.
        respuesta = self.client.get(
            reverse("detalle_producto", args=[9999])
        )

        # Comprueba que el recurso no encontrado devuelva un 404.
        self.assertEqual(respuesta.status_code, 404)

    # PRUEBA 6:
    # Comprueba que no se pueda abrir el detalle de un producto
    # que existe, pero que está marcado como no disponible.
    def test_detalle_de_producto_no_disponible_da_404(self):

        # Busca el producto oculto que se creó en setUp.
        producto = Producto.objects.get(
            nombre="Producto oculto"
        )

        # Intenta consultar su página de detalle.
        respuesta = self.client.get(
            reverse("detalle_producto", args=[producto.id])
        )

        # Comprueba que la aplicación responda con 404.
        # Aunque el producto exista, no está disponible para el público.
        self.assertEqual(respuesta.status_code, 404)


# Agrupa las pruebas de la funcionalidad que carga los datos de ejemplo.
class InicializarTests(TestCase):

    # PRUEBA 7:
    # Comprueba que ejecutar varias veces la carga de datos de ejemplo
    # no genere categorías, productos o servicios duplicados.
    def test_cargar_datos_dos_veces_no_duplica(self):

        # Crea un superusuario para tener permisos administrativos.
        administrador = User.objects.create_superuser(
            username="root",
            email="root@correo.example",
            password="ClaveSegura#2026"
        )

        # Inicia sesión como administrador.
        # Así puede acceder a una funcionalidad restringida.
        self.client.force_login(administrador)

        # Ejecuta por primera vez la funcionalidad de inicialización.
        self.client.get(reverse("inicializar"))

        # Ejecuta por segunda vez la misma funcionalidad.
        # La finalidad es comprobar que no se repitan los datos.
        self.client.get(reverse("inicializar"))

        # Comprueba que solamente existan cuatro categorías.
        self.assertEqual(Categoria.objects.count(), 4)

        # Comprueba que solamente existan doce productos.
        self.assertEqual(Producto.objects.count(), 12)

        # Comprueba que solamente existan cinco servicios.
        self.assertEqual(Servicio.objects.count(), 5)

    # PRUEBA 8:
    # Comprueba que un visitante sin iniciar sesión
    # no pueda ejecutar la carga de datos de ejemplo.
    def test_visitante_anonimo_es_enviado_al_login(self):

        # Envía una solicitud GET sin haber iniciado sesión.
        respuesta = self.client.get(
            reverse("inicializar")
        )

        # Comprueba que Django responda con una redirección.
        self.assertEqual(respuesta.status_code, 302)

        # Comprueba que la redirección lleve al inicio de sesión.
        self.assertIn(reverse("login"), respuesta.url)
"""Datos iniciales de ejemplo. Se cargan automáticamente si la base está vacía.

IMPORTANTE: precios, ingredientes, vida útil y existencias son de EJEMPLO
(el Plan de Exportación indica que la formulación definitiva está por confirmar).
"""
from flask import current_app

from .extensions import db
from .models import Coupon, Product, User

ING_KAHLUA = ("Chocolate semiamargo (pasta de cacao, azúcar, manteca de cacao, emulsificante: "
              "lecitina de soya), crema de leche, café de especialidad, licor de café (Kahlúa), mantequilla.")
ING_AMARETTO = ("Chocolate semiamargo (pasta de cacao, azúcar, manteca de cacao, emulsificante: "
                "lecitina de soya), crema de leche, licor Amaretto, mantequilla, extracto de vainilla.")
ING_MIX = ING_KAHLUA + " / " + ING_AMARETTO

ALERGENOS = "Contiene leche y soya. Puede contener trazas de almendra y otros frutos secos."
CONSERVACION = "Lugar fresco y seco, lejos de la luz solar directa. No refrigerar."
VIDA_UTIL = "45 días (por confirmar con pruebas)"

PRODUCTS = [
    {
        "slug": "edicion-brasil", "name": "Meu Bem Edición Brasil", "edition": "brasil",
        "tagline": "Energía, calidez y naturaleza tropical en 6 piezas.",
        "description": ("Nuestra caja insignia para el mercado brasileño. Seis chocolates rellenos "
                        "decorados con elementos inspirados en Río de Janeiro: el Pan de Azúcar, "
                        "palmeras y el sol tropical. Pensada como recuerdo gastronómico para regalar."),
        "flavors": "Café con Kahlúa, Amaretto", "price": 320, "stock": 60, "featured": True,
        "ingredients": ING_MIX,
    },
    {
        "slug": "edicion-japon", "name": "Meu Bem Edición Japón", "edition": "japon",
        "tagline": "Armonía y delicadeza: sakura, ondas y el Monte Fuji.",
        "description": ("Una presentación sobria y equilibrada, con flores de sakura y el Monte Fuji "
                        "como ilustración principal. Seis piezas rellenas de café con Kahlúa y Amaretto."),
        "flavors": "Café con Kahlúa, Amaretto", "price": 340, "stock": 40, "featured": True,
        "ingredients": ING_MIX,
    },
    {
        "slug": "edicion-portugal", "name": "Meu Bem Edición Portugal", "edition": "portugal",
        "tagline": "Tradición y elegancia en azulejo azul.",
        "description": ("Inspirada en los azulejos tradicionales y los monumentos históricos de "
                        "Portugal. Una caja elegante y artesanal con seis chocolates rellenos."),
        "flavors": "Café con Kahlúa, Amaretto", "price": 340, "stock": 40, "featured": True,
        "ingredients": ING_MIX,
    },
    {
        "slug": "edicion-hidalgo", "name": "Meu Bem Edición Hidalgo", "edition": "hidalgo",
        "tagline": "Hecho en Tolcayuca: un detalle con sabor a casa.",
        "description": ("La edición local, con el Reloj Monumental de Pachuca. Ideal para regalar "
                        "a quien visita Hidalgo o para llevar un pedacito de México a cualquier parte."),
        "flavors": "Café con Kahlúa, Amaretto", "price": 290, "stock": 80, "featured": True,
        "ingredients": ING_MIX,
    },
    {
        "slug": "caja-cafe-kahlua", "name": "Caja Café con Kahlúa", "edition": "clasica",
        "tagline": "Seis piezas de café de especialidad con licor de café.",
        "description": "Para los amantes del café: un relleno cremoso de café con Kahlúa en chocolate semiamargo.",
        "flavors": "Café con Kahlúa", "price": 280, "stock": 50,
        "ingredients": ING_KAHLUA,
    },
    {
        "slug": "caja-amaretto", "name": "Caja Amaretto", "edition": "clasica",
        "tagline": "Seis piezas con el aroma dulce del Amaretto.",
        "description": "Relleno suave de Amaretto y vainilla cubierto con chocolate semiamargo.",
        "flavors": "Amaretto", "price": 280, "stock": 50,
        "ingredients": ING_AMARETTO,
    },
    {
        "slug": "set-regalo-trotamundos", "name": "Set Regalo Trotamundos (3 cajas)", "edition": "clasica",
        "tagline": "Brasil, Japón y Portugal en un solo regalo.",
        "description": ("Las tres ediciones internacionales juntas en una bolsa de regalo. 18 piezas, "
                        "180 g netos. Perfecto para eventos corporativos y regalos especiales."),
        "flavors": "Café con Kahlúa, Amaretto", "price": 920, "stock": 20, "pieces": 18,
        "net_weight_g": 180, "package": "Bolsa de regalo con 3 cajas de cartón rígido",
        "ingredients": ING_MIX,
    },
]


def seed_if_empty():
    if Product.query.first() is None:
        for data in PRODUCTS:
            p = Product(allergens=ALERGENOS, storage=CONSERVACION, shelf_life=VIDA_UTIL, **data)
            db.session.add(p)
        db.session.add(Coupon(code="BEMVINDO10", percent=10, description="10% en tu primera compra"))

    # La marca ya no usa "koffeeMoon": corrige productos guardados con la marca anterior.
    Product.query.filter(Product.brand.ilike("%koffee%")).update(
        {Product.brand: "Meu Bem"}, synchronize_session=False
    )

    # 🥚 Cupón secreto del desarrollador (se puede desactivar desde /admin/cupones).
    if Coupon.query.filter_by(code="RIATASHI").first() is None:
        db.session.add(Coupon(code="RIATASHI", percent=5, description="Huevo de pascua de Riatashi"))

    email = current_app.config["ADMIN_EMAIL"]
    if User.query.filter_by(email=email).first() is None:
        admin = User(name="Administración Meu Bem", email=email, is_admin=True)
        admin.set_password(current_app.config["ADMIN_PASSWORD"])
        db.session.add(admin)

    db.session.commit()

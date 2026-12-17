from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db, login_manager

ORDER_STATUSES = [
    "Pendiente de pago",
    "Pagado",
    "En preparación",
    "Enviado",
    "Entregado",
    "Cancelado",
]

EDITIONS = {
    "brasil": "Edición Brasil",
    "japon": "Edición Japón",
    "portugal": "Edición Portugal",
    "hidalgo": "Edición Hidalgo",
    "clasica": "Colección Clásica",
}

BUSINESS_TYPES = [
    "Tienda duty free / aeropuerto",
    "Tienda de recuerdos turísticos",
    "Cafetería o pastelería",
    "Tienda gourmet / regalos",
    "Hotel o establecimiento turístico",
    "Distribuidor / importador",
    "Eventos corporativos",
    "Otro",
]


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(160), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(40))
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    orders = db.relationship("Order", backref="user", lazy="dynamic")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(120), unique=True, nullable=False)
    name = db.Column(db.String(160), nullable=False)
    edition = db.Column(db.String(40), nullable=False, default="clasica")
    tagline = db.Column(db.String(200))
    description = db.Column(db.Text)
    flavors = db.Column(db.String(200))  # ej. "Café con Kahlúa, Amaretto"
    price = db.Column(db.Float, nullable=False)  # MXN
    stock = db.Column(db.Integer, default=0)

    # Ficha técnica (según el Plan de Exportación, cap. 2.1.1)
    product_type = db.Column(db.String(120), default="Chocolates rellenos")
    ingredients = db.Column(db.Text)
    allergens = db.Column(db.String(255))
    pieces = db.Column(db.Integer, default=6)
    unit_weight_g = db.Column(db.Integer, default=10)
    net_weight_g = db.Column(db.Integer, default=60)
    package = db.Column(db.String(160), default="Caja de cartón rígido con charola interior")
    shelf_life = db.Column(db.String(120))
    storage = db.Column(db.String(200))
    storage_temp = db.Column(db.String(60), default="15 °C a 18 °C")
    origin = db.Column(db.String(60), default="México")
    brand = db.Column(db.String(80), default="Meu Bem")

    contains_alcohol = db.Column(db.Boolean, default=True)
    kosher_ingredients = db.Column(db.Boolean, default=True)
    featured = db.Column(db.Boolean, default=False)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def edition_label(self):
        return EDITIONS.get(self.edition, self.edition.title())

    @property
    def in_stock(self):
        return self.stock > 0


class Coupon(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(40), unique=True, nullable=False)
    percent = db.Column(db.Integer, nullable=False)
    description = db.Column(db.String(160))
    active = db.Column(db.Boolean, default=True)


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    folio = db.Column(db.String(30), unique=True, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))

    customer_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(160), nullable=False)
    phone = db.Column(db.String(40))
    shipping_zone = db.Column(db.String(20), nullable=False)
    country = db.Column(db.String(60))
    city = db.Column(db.String(120))
    address = db.Column(db.String(255))
    postal_code = db.Column(db.String(20))

    gift_wrap = db.Column(db.Boolean, default=False)
    gift_message = db.Column(db.String(300))

    subtotal = db.Column(db.Float, nullable=False)  # todos los montos en MXN
    discount = db.Column(db.Float, default=0)
    shipping_cost = db.Column(db.Float, default=0)
    gift_wrap_cost = db.Column(db.Float, default=0)
    total = db.Column(db.Float, nullable=False)
    coupon_code = db.Column(db.String(40))

    currency = db.Column(db.String(3), default="MXN")  # moneda que vio el cliente
    exchange_rate = db.Column(db.Float, default=1.0)
    payment_method = db.Column(db.String(30))
    status = db.Column(db.String(30), default=ORDER_STATUSES[0])
    admin_notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    items = db.relationship("OrderItem", backref="order", cascade="all, delete-orphan")


class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("product.id"))
    product_name = db.Column(db.String(160), nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Integer, nullable=False)

    product = db.relationship("Product")

    @property
    def subtotal(self):
        return self.unit_price * self.quantity


class WholesaleInquiry(db.Model):
    """Solicitudes B2B: duty free, cafeterías, distribuidores, etc."""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    company = db.Column(db.String(160), nullable=False)
    email = db.Column(db.String(160), nullable=False)
    phone = db.Column(db.String(40))
    country = db.Column(db.String(60), nullable=False)
    business_type = db.Column(db.String(80))
    estimated_volume = db.Column(db.String(80))
    message = db.Column(db.Text)
    attended = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

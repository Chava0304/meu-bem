"""Utilidades: monedas, carrito en sesión y helpers para las plantillas."""
from functools import wraps
from urllib.parse import urlparse

from flask import abort, current_app, request, session
from flask_login import current_user

from .extensions import db
from .models import EDITIONS, ORDER_STATUSES, Coupon, Product


# ----------------------------------------------------------------- monedas
def current_currency():
    code = session.get("currency", "MXN")
    return code if code in current_app.config["CURRENCIES"] else "MXN"


def format_money(amount_mxn, code=None, rate=None):
    """Convierte un monto en MXN a la moneda indicada y lo formatea."""
    code = code or current_currency()
    cur = current_app.config["CURRENCIES"][code]
    value = (amount_mxn or 0) * (rate if rate is not None else cur["rate"])
    return f"{cur['symbol']}{value:,.{cur['decimals']}f} {code}"


def format_mxn(amount):
    return format_money(amount, "MXN")


# ----------------------------------------------------------------- carrito
def _cart():
    return session.setdefault("cart", {})


def cart_set(product_id, qty):
    cart = _cart()
    if qty <= 0:
        cart.pop(str(product_id), None)
    else:
        cart[str(product_id)] = qty
    session.modified = True


def cart_add(product_id, qty):
    cart_set(product_id, _cart().get(str(product_id), 0) + qty)


def cart_clear():
    session.pop("cart", None)
    session.pop("coupon", None)


def cart_count():
    return sum(session.get("cart", {}).values())


def active_coupon():
    code = session.get("coupon")
    if not code:
        return None
    return Coupon.query.filter_by(code=code, active=True).first()


def shipping_cost_for(zone, subtotal_after_discount):
    zones = current_app.config["SHIPPING_ZONES"]
    z = zones.get(zone)
    if not z:
        return 0
    if z["free_over"] is not None and subtotal_after_discount >= z["free_over"]:
        return 0
    return z["cost"]


def cart_summary(zone="MX", gift_wrap=False):
    raw = session.get("cart", {})
    ids = [int(i) for i in raw]
    products = {p.id: p for p in Product.query.filter(Product.id.in_(ids)).all()} if ids else {}

    items = []
    for pid, qty in raw.items():
        p = products.get(int(pid))
        if not p or not p.active:
            continue
        items.append({"product": p, "qty": qty, "subtotal": p.price * qty})

    subtotal = sum(i["subtotal"] for i in items)
    coupon = active_coupon()
    discount = round(subtotal * coupon.percent / 100, 2) if coupon else 0
    after_discount = subtotal - discount
    shipping = shipping_cost_for(zone, after_discount) if items else 0
    gift_cost = current_app.config["GIFT_WRAP_PRICE"] if (gift_wrap and items) else 0

    return {
        "items": items,
        "subtotal": subtotal,
        "coupon": coupon,
        "discount": discount,
        "after_discount": after_discount,
        "zone": zone,
        "shipping": shipping,
        "gift_cost": gift_cost,
        "total": after_discount + shipping + gift_cost,
        "has_alcohol": any(i["product"].contains_alcohol for i in items),
    }


# ----------------------------------------------------------------- varios
def is_safe_url(target):
    if not target:
        return False
    host = urlparse(request.host_url)
    test = urlparse(target)
    return test.scheme in ("http", "https", "") and (not test.netloc or test.netloc == host.netloc)


def admin_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(404)
        return view(*args, **kwargs)
    return wrapper


def register_template_helpers(app):
    app.jinja_env.filters["money"] = format_money
    app.jinja_env.filters["mxn"] = format_mxn
    app.jinja_env.filters["fecha"] = lambda d: d.strftime("%d/%m/%Y %H:%M") if d else ""

    @app.context_processor
    def inject_globals():
        return {
            "cart_count": cart_count(),
            "currencies": app.config["CURRENCIES"],
            "current_currency": current_currency(),
            "shipping_zones": app.config["SHIPPING_ZONES"],
            "editions": EDITIONS,
            "order_statuses": ORDER_STATUSES,
        }


__all__ = ["db"]

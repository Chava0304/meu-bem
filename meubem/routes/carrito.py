import secrets
from datetime import datetime

from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, session, url_for
from flask_login import current_user

from ..extensions import db
from ..helpers import (cart_add, cart_clear, cart_count, cart_set, cart_summary, current_currency,
                       format_money, shipping_cost_for)
from ..models import Coupon, Order, OrderItem, Product

bp = Blueprint("carrito", __name__, url_prefix="/carrito")

MAX_QTY = 50


def _qty(value, default=1):
    try:
        return max(0, min(MAX_QTY, int(value)))
    except (TypeError, ValueError):
        return default


@bp.route("/")
def ver():
    zona = request.args.get("zona", "MX")
    if zona not in current_app.config["SHIPPING_ZONES"]:
        zona = "MX"
    return render_template("carrito/carrito.html", s=cart_summary(zona), zona=zona)


@bp.route("/agregar/<int:product_id>", methods=["POST"])
def agregar(product_id):
    p = db.session.get(Product, product_id)
    if not p or not p.active:
        abort(404)
    qty = _qty(request.form.get("cantidad"), 1) or 1
    en_carrito = session.get("cart", {}).get(str(p.id), 0)
    if en_carrito + qty > p.stock:
        flash(f"Solo quedan {p.stock} unidades de {p.name}.", "error")
    else:
        cart_add(p.id, qty)
        flash(f"Agregaste {qty} × {p.name} al carrito.", "success")
    if request.form.get("ir_al_carrito"):
        return redirect(url_for("carrito.ver"))
    return redirect(request.form.get("volver") or url_for("tienda.producto", slug=p.slug))


@bp.route("/actualizar/<int:product_id>", methods=["POST"])
def actualizar(product_id):
    p = db.session.get(Product, product_id)
    if not p:
        abort(404)
    qty = _qty(request.form.get("cantidad"), 0)
    if qty > p.stock:
        qty = p.stock
        flash(f"Ajustamos la cantidad: solo hay {p.stock} disponibles.", "info")
    cart_set(p.id, qty)
    return redirect(url_for("carrito.ver"))


@bp.route("/eliminar/<int:product_id>", methods=["POST"])
def eliminar(product_id):
    cart_set(product_id, 0)
    flash("Producto eliminado del carrito.", "info")
    return redirect(url_for("carrito.ver"))


@bp.route("/cupon", methods=["POST"])
def cupon():
    if request.form.get("quitar"):
        session.pop("coupon", None)
        flash("Cupón eliminado.", "info")
        return redirect(url_for("carrito.ver"))
    code = request.form.get("codigo", "").strip().upper()
    c = Coupon.query.filter_by(code=code, active=True).first()
    if c:
        session["coupon"] = c.code
        if c.code == "RIATASHI":  # 🥚
            flash(f"🌙 ¡Cupón secreto del desarrollador! Riatashi te regala {c.percent}% de descuento.", "egg")
        else:
            flash(f"Cupón {c.code} aplicado: {c.percent}% de descuento.", "success")
    else:
        flash("Ese cupón no existe o ya no está activo.", "error")
    return redirect(url_for("carrito.ver"))


@bp.route("/checkout", methods=["GET", "POST"])
def checkout():
    if cart_count() == 0:
        flash("Tu carrito está vacío.", "info")
        return redirect(url_for("tienda.catalogo"))

    cfg = current_app.config
    zones = cfg["SHIPPING_ZONES"]
    form = request.form if request.method == "POST" else {}
    zona = form.get("zona") or request.args.get("zona") or "MX"
    if zona not in zones:
        zona = "MX"
    gift = bool(form.get("envoltura"))
    s = cart_summary(zona, gift)

    if request.method == "POST":
        errors = []
        required = {"nombre": "Nombre", "email": "Correo electrónico", "telefono": "Teléfono"}
        if zones[zona]["needs_address"]:
            required.update({"direccion": "Dirección", "ciudad": "Ciudad", "cp": "Código postal"})
        for field, label in required.items():
            if not form.get(field, "").strip():
                errors.append(f"El campo «{label}» es obligatorio.")
        if "@" not in form.get("email", ""):
            errors.append("Escribe un correo electrónico válido.")
        if s["has_alcohol"] and not form.get("mayor_edad"):
            errors.append("Tu pedido contiene chocolates con licor: confirma que eres mayor de edad.")
        if not form.get("privacidad"):
            errors.append("Debes aceptar el aviso de privacidad.")
        metodo = form.get("pago")
        if metodo not in cfg["PAYMENT_METHODS"]:
            errors.append("Selecciona un método de pago.")
        elif metodo == "tienda" and zona != "PICKUP":
            errors.append("El pago en tienda solo aplica si recoges tu pedido en Tolcayuca.")
        for item in s["items"]:
            if item["qty"] > item["product"].stock:
                errors.append(f"Solo quedan {item['product'].stock} unidades de {item['product'].name}.")

        if errors:
            for e in errors:
                flash(e, "error")
        else:
            code = current_currency()
            order = Order(
                folio=f"MB-{datetime.now():%y%m%d}-{secrets.token_hex(3).upper()}",
                user_id=current_user.id if current_user.is_authenticated else None,
                customer_name=form["nombre"].strip(),
                email=form["email"].strip().lower(),
                phone=form.get("telefono", "").strip(),
                shipping_zone=zona,
                country=zones[zona]["label"].split(" – ")[0],
                city=form.get("ciudad", "").strip(),
                address=form.get("direccion", "").strip(),
                postal_code=form.get("cp", "").strip(),
                gift_wrap=gift,
                gift_message=form.get("mensaje_regalo", "").strip()[:300] or None,
                subtotal=s["subtotal"], discount=s["discount"], shipping_cost=s["shipping"],
                gift_wrap_cost=s["gift_cost"], total=s["total"],
                coupon_code=s["coupon"].code if s["coupon"] else None,
                currency=code, exchange_rate=cfg["CURRENCIES"][code]["rate"],
                payment_method=metodo,
            )
            for item in s["items"]:
                p = item["product"]
                order.items.append(OrderItem(product_id=p.id, product_name=p.name,
                                             unit_price=p.price, quantity=item["qty"]))
                p.stock -= item["qty"]
            db.session.add(order)
            db.session.commit()

            cart_clear()
            session.setdefault("mis_folios", []).append(order.folio)
            session.modified = True
            return redirect(url_for("carrito.confirmacion", folio=order.folio))

    # Costos por zona ya convertidos, para recalcular el total en el navegador.
    cur = cfg["CURRENCIES"][current_currency()]
    zone_costs = {z: shipping_cost_for(z, s["after_discount"]) * cur["rate"] for z in zones}
    precios_js = {
        "base": s["after_discount"] * cur["rate"],
        "gift": cfg["GIFT_WRAP_PRICE"] * cur["rate"],
        "zones": zone_costs,
        "symbol": cur["symbol"], "code": current_currency(), "decimals": cur["decimals"],
    }

    if not form and current_user.is_authenticated:
        form = {"nombre": current_user.name, "email": current_user.email,
                "telefono": current_user.phone or ""}

    return render_template("carrito/checkout.html", s=s, zona=zona, form=form,
                           precios_js=precios_js, metodos=cfg["PAYMENT_METHODS"],
                           gift_price=format_money(cfg["GIFT_WRAP_PRICE"]))


@bp.route("/confirmacion/<folio>")
def confirmacion(folio):
    order = Order.query.filter_by(folio=folio).first_or_404()
    es_dueno = current_user.is_authenticated and (order.user_id == current_user.id or current_user.is_admin)
    if folio not in session.get("mis_folios", []) and not es_dueno:
        abort(404)
    return render_template("carrito/confirmacion.html", o=order)


@bp.route("/rastrear", methods=["GET", "POST"])
def rastrear():
    order = None
    if request.method == "POST":
        folio = request.form.get("folio", "").strip().upper()
        email = request.form.get("email", "").strip().lower()
        order = Order.query.filter_by(folio=folio, email=email).first()
        if not order:
            flash("No encontramos un pedido con ese folio y correo.", "error")
    return render_template("carrito/rastrear.html", o=order)

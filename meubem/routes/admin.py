"""Panel de administración: pedidos, inventario, mayoristas y cupones."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import login_required
from sqlalchemy import func

from ..extensions import db
from ..helpers import admin_required
from ..models import EDITIONS, ORDER_STATUSES, Coupon, Order, OrderItem, Product, WholesaleInquiry

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.before_request
@login_required
@admin_required
def proteger():
    pass


@bp.route("/")
def dashboard():
    validos = Order.query.filter(Order.status != "Cancelado")
    ventas = db.session.query(func.coalesce(func.sum(Order.total), 0)).filter(Order.status != "Cancelado").scalar()
    por_estado = dict(db.session.query(Order.status, func.count(Order.id)).group_by(Order.status).all())
    top = (db.session.query(OrderItem.product_name, func.sum(OrderItem.quantity).label("u"))
           .join(Order).filter(Order.status != "Cancelado")
           .group_by(OrderItem.product_name).order_by(func.sum(OrderItem.quantity).desc()).limit(5).all())
    from flask import current_app
    stock_bajo = Product.query.filter(Product.stock <= current_app.config["LOW_STOCK_THRESHOLD"]).all()
    return render_template(
        "admin/dashboard.html",
        ventas=ventas, num_pedidos=validos.count(),
        ticket=(ventas / validos.count()) if validos.count() else 0,
        por_estado=por_estado, top=top, stock_bajo=stock_bajo,
        recientes=Order.query.order_by(Order.created_at.desc()).limit(8).all(),
        mayoristas_pend=WholesaleInquiry.query.filter_by(attended=False).count(),
    )


@bp.route("/pedidos")
def pedidos():
    estado = request.args.get("estado", "")
    q = Order.query
    if estado in ORDER_STATUSES:
        q = q.filter_by(status=estado)
    return render_template("admin/pedidos.html", pedidos=q.order_by(Order.created_at.desc()).all(), estado=estado)


@bp.route("/pedidos/<int:order_id>", methods=["GET", "POST"])
def pedido(order_id):
    o = db.session.get(Order, order_id) or abort(404)
    if request.method == "POST":
        nuevo = request.form.get("estado")
        if nuevo in ORDER_STATUSES:
            if nuevo == "Cancelado" and o.status != "Cancelado":
                for it in o.items:  # devolver existencias
                    if it.product:
                        it.product.stock += it.quantity
            o.status = nuevo
        o.admin_notes = request.form.get("notas", "").strip()
        db.session.commit()
        flash("Pedido actualizado.", "success")
        return redirect(url_for("admin.pedido", order_id=o.id))
    return render_template("admin/pedido.html", o=o)


@bp.route("/productos")
def productos():
    return render_template("admin/productos.html", productos=Product.query.order_by(Product.id).all())


@bp.route("/productos/nuevo", methods=["GET", "POST"])
@bp.route("/productos/<int:product_id>", methods=["GET", "POST"])
def producto(product_id=None):
    p = db.session.get(Product, product_id) if product_id else Product()
    if product_id and not p:
        abort(404)
    if request.method == "POST":
        f = request.form
        try:
            p.name = f["name"].strip()
            p.slug = f["slug"].strip().lower().replace(" ", "-")
            p.edition = f["edition"] if f["edition"] in EDITIONS else "clasica"
            p.tagline = f.get("tagline", "").strip()
            p.description = f.get("description", "").strip()
            p.flavors = f.get("flavors", "").strip()
            p.price = float(f["price"])
            p.stock = int(f["stock"])
            p.pieces = int(f.get("pieces") or 6)
            p.net_weight_g = int(f.get("net_weight_g") or 60)
            p.ingredients = f.get("ingredients", "").strip()
            p.allergens = f.get("allergens", "").strip()
            p.shelf_life = f.get("shelf_life", "").strip()
            p.storage = f.get("storage", "").strip()
            p.contains_alcohol = bool(f.get("contains_alcohol"))
            p.kosher_ingredients = bool(f.get("kosher_ingredients"))
            p.featured = bool(f.get("featured"))
            p.active = bool(f.get("active"))
        except (KeyError, ValueError):
            flash("Revisa los campos: nombre, slug, precio y existencias son obligatorios y numéricos.", "error")
            return render_template("admin/producto_form.html", p=p)
        dup = Product.query.filter(Product.slug == p.slug, Product.id != (p.id or 0)).first()
        if not p.name or not p.slug or dup:
            flash("El nombre es obligatorio y el slug debe ser único.", "error")
            return render_template("admin/producto_form.html", p=p)
        db.session.add(p)
        db.session.commit()
        flash("Producto guardado.", "success")
        return redirect(url_for("admin.productos"))
    return render_template("admin/producto_form.html", p=p)


@bp.route("/productos/<int:product_id>/stock", methods=["POST"])
def ajustar_stock(product_id):
    p = db.session.get(Product, product_id) or abort(404)
    try:
        p.stock = max(0, int(request.form.get("stock", p.stock)))
        db.session.commit()
        flash(f"Existencias de {p.name}: {p.stock}.", "success")
    except ValueError:
        flash("Cantidad inválida.", "error")
    return redirect(url_for("admin.productos"))


@bp.route("/mayoristas")
def mayoristas():
    return render_template("admin/mayoristas.html",
                           solicitudes=WholesaleInquiry.query.order_by(WholesaleInquiry.created_at.desc()).all())


@bp.route("/mayoristas/<int:inq_id>/atendida", methods=["POST"])
def mayorista_atendida(inq_id):
    s = db.session.get(WholesaleInquiry, inq_id) or abort(404)
    s.attended = not s.attended
    db.session.commit()
    return redirect(url_for("admin.mayoristas"))


@bp.route("/cupones", methods=["GET", "POST"])
def cupones():
    if request.method == "POST":
        code = request.form.get("code", "").strip().upper()
        try:
            pct = int(request.form.get("percent", 0))
        except ValueError:
            pct = 0
        if not code or not 1 <= pct <= 90 or Coupon.query.filter_by(code=code).first():
            flash("Código inválido o repetido (porcentaje entre 1 y 90).", "error")
        else:
            db.session.add(Coupon(code=code, percent=pct, description=request.form.get("description", "")))
            db.session.commit()
            flash(f"Cupón {code} creado.", "success")
        return redirect(url_for("admin.cupones"))
    return render_template("admin/cupones.html", cupones=Coupon.query.all())


@bp.route("/cupones/<int:cid>/toggle", methods=["POST"])
def cupon_toggle(cid):
    c = db.session.get(Coupon, cid) or abort(404)
    c.active = not c.active
    db.session.commit()
    return redirect(url_for("admin.cupones"))

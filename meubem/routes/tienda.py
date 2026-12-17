from flask import Blueprint, abort, current_app, redirect, render_template, request, session, url_for

from ..helpers import is_safe_url
from ..models import EDITIONS, Product

bp = Blueprint("tienda", __name__)


@bp.route("/")
def inicio():
    destacados = Product.query.filter_by(active=True, featured=True).all()
    return render_template("tienda/inicio.html", destacados=destacados)


@bp.route("/catalogo")
def catalogo():
    edicion = request.args.get("edicion", "")
    sabor = request.args.get("sabor", "")
    q = request.args.get("q", "").strip()
    orden = request.args.get("orden", "destacados")

    if q.lower() == "riatashi":  # 🥚
        return redirect(url_for("paginas.riatashi", via="buscador"))

    query = Product.query.filter_by(active=True)
    if edicion in EDITIONS:
        query = query.filter_by(edition=edicion)
    if sabor:
        query = query.filter(Product.flavors.ilike(f"%{sabor}%"))
    if q:
        query = query.filter(Product.name.ilike(f"%{q}%") | Product.description.ilike(f"%{q}%"))

    if orden == "precio_asc":
        query = query.order_by(Product.price.asc())
    elif orden == "precio_desc":
        query = query.order_by(Product.price.desc())
    else:
        query = query.order_by(Product.featured.desc(), Product.id.asc())

    return render_template("tienda/catalogo.html", productos=query.all(),
                           edicion=edicion, sabor=sabor, q=q, orden=orden)


@bp.route("/producto/<slug>")
def producto(slug):
    p = Product.query.filter_by(slug=slug, active=True).first()
    if not p:
        abort(404)
    relacionados = (Product.query.filter(Product.active.is_(True), Product.id != p.id)
                    .order_by(Product.featured.desc()).limit(3).all())
    return render_template("tienda/producto.html", p=p, relacionados=relacionados)


@bp.route("/moneda", methods=["POST"])
def cambiar_moneda():
    code = request.form.get("currency", "MXN")
    if code in current_app.config["CURRENCIES"]:
        session["currency"] = code
    back = request.referrer
    return redirect(back if is_safe_url(back) else url_for("tienda.inicio"))

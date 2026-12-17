from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from ..extensions import db
from ..helpers import is_safe_url
from ..models import Order, User

bp = Blueprint("cuenta", __name__, url_prefix="/cuenta")


@bp.route("/registro", methods=["GET", "POST"])
def registro():
    if current_user.is_authenticated:
        return redirect(url_for("cuenta.mis_pedidos"))
    form = request.form
    if request.method == "POST":
        nombre = form.get("nombre", "").strip()
        email = form.get("email", "").strip().lower()
        pwd = form.get("password", "")
        errors = []
        if not nombre:
            errors.append("Escribe tu nombre.")
        if "@" not in email:
            errors.append("Escribe un correo válido.")
        if len(pwd) < 8:
            errors.append("La contraseña debe tener al menos 8 caracteres.")
        if pwd != form.get("password2", ""):
            errors.append("Las contraseñas no coinciden.")
        if User.query.filter_by(email=email).first():
            errors.append("Ya existe una cuenta con ese correo.")
        if errors:
            for e in errors:
                flash(e, "error")
        else:
            u = User(name=nombre, email=email, phone=form.get("telefono", "").strip())
            u.set_password(pwd)
            db.session.add(u)
            db.session.commit()
            login_user(u)
            flash(f"¡Bienvenida/o a Meu Bem, {u.name}!", "success")
            return redirect(url_for("tienda.inicio"))
    return render_template("cuenta/registro.html", form=form)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("tienda.inicio"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        u = User.query.filter_by(email=email).first()
        if u and u.check_password(request.form.get("password", "")):
            login_user(u, remember=bool(request.form.get("recordar")))
            flash(f"Hola de nuevo, {u.name}.", "success")
            nxt = request.args.get("next")
            if is_safe_url(nxt):
                return redirect(nxt)
            return redirect(url_for("admin.dashboard" if u.is_admin else "tienda.inicio"))
        flash("Correo o contraseña incorrectos.", "error")
    return render_template("cuenta/login.html")


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Cerraste sesión.", "info")
    return redirect(url_for("tienda.inicio"))


@bp.route("/mis-pedidos")
@login_required
def mis_pedidos():
    pedidos = current_user.orders.order_by(Order.created_at.desc()).all()
    return render_template("cuenta/mis_pedidos.html", pedidos=pedidos)


@bp.route("/pedido/<folio>")
@login_required
def pedido(folio):
    o = Order.query.filter_by(folio=folio).first_or_404()
    if o.user_id != current_user.id and not current_user.is_admin:
        abort(404)
    return render_template("carrito/confirmacion.html", o=o, desde_cuenta=True)

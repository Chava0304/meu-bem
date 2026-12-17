from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..extensions import db
from ..models import BUSINESS_TYPES, WholesaleInquiry

bp = Blueprint("paginas", __name__)


@bp.route("/nosotros")
def nosotros():
    return render_template("paginas/nosotros.html")


@bp.route("/riatashi")
def riatashi():
    """🥚 Página secreta del desarrollador (no está enlazada en ningún menú)."""
    return render_template("paginas/riatashi.html")


@bp.route("/envios-y-conservacion")
def envios():
    return render_template("paginas/envios.html")


@bp.route("/mayoristas", methods=["GET", "POST"])
def mayoristas():
    form = request.form
    if request.method == "POST":
        required = {"nombre": "Nombre", "empresa": "Empresa", "email": "Correo", "pais": "País"}
        errors = [f"El campo «{l}» es obligatorio." for f, l in required.items() if not form.get(f, "").strip()]
        if form.get("email") and "@" not in form.get("email"):
            errors.append("Escribe un correo válido.")
        if errors:
            for e in errors:
                flash(e, "error")
        else:
            db.session.add(WholesaleInquiry(
                name=form["nombre"].strip(), company=form["empresa"].strip(),
                email=form["email"].strip().lower(), phone=form.get("telefono", "").strip(),
                country=form["pais"].strip(), business_type=form.get("tipo"),
                estimated_volume=form.get("volumen"), message=form.get("mensaje", "").strip(),
            ))
            db.session.commit()
            flash("¡Gracias! Nuestro equipo de comercio exterior te contactará pronto.", "success")
            return redirect(url_for("paginas.mayoristas"))
    return render_template("paginas/mayoristas.html", form=form, tipos=BUSINESS_TYPES)

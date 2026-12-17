from flask import Flask, render_template

from config import Config
from .extensions import csrf, db, login_manager


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "cuenta.login"
    login_manager.login_message = "Inicia sesión para continuar."
    login_manager.login_message_category = "info"

    from .routes.admin import bp as admin_bp
    from .routes.carrito import bp as carrito_bp
    from .routes.cuenta import bp as cuenta_bp
    from .routes.paginas import bp as paginas_bp
    from .routes.tienda import bp as tienda_bp

    app.register_blueprint(tienda_bp)
    app.register_blueprint(carrito_bp)
    app.register_blueprint(cuenta_bp)
    app.register_blueprint(paginas_bp)
    app.register_blueprint(admin_bp)

    from .helpers import register_template_helpers
    register_template_helpers(app)

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("errores/404.html"), 404

    with app.app_context():
        db.create_all()
        from .seed import seed_if_empty
        seed_if_empty()

    return app

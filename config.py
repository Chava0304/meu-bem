"""Configuración general de la tienda Meu Bem.

Los precios, tipos de cambio y costos de envío son DE EJEMPLO.
Ajústalos con los datos reales de la empresa antes de publicar.
"""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
os.makedirs(INSTANCE_DIR, exist_ok=True)


def _load_env_file(path):
    """Lee líneas CLAVE=valor del archivo .env (claves privadas, NO se suben a GitHub)."""
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())


_load_env_file(os.path.join(BASE_DIR, ".env"))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-cambia-esta-clave-en-produccion")
    # Muestra la franja "sitio de demostración" (ponlo en 0 en el .env cuando vendas de verdad).
    DEMO_MODE = os.environ.get("DEMO_MODE", "1") == "1"
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///" + os.path.join(INSTANCE_DIR, "meubem.db")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Usuario administrador que se crea la primera vez (solo para desarrollo).
    ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "admin@meubem.local")
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "cambia-esta-contrasena")

    # Monedas: los precios se guardan en MXN y se convierten con "rate".
    # Tipos de cambio de referencia; actualízalos o conéctalos a una API.
    CURRENCIES = {
        "MXN": {"symbol": "$", "rate": 1.0, "decimals": 2, "label": "Peso mexicano"},
        "BRL": {"symbol": "R$", "rate": 0.30, "decimals": 2, "label": "Real brasileño"},
        "USD": {"symbol": "US$", "rate": 0.055, "decimals": 2, "label": "Dólar estadounidense"},
        "EUR": {"symbol": "€", "rate": 0.051, "decimals": 2, "label": "Euro"},
        "JPY": {"symbol": "¥", "rate": 8.4, "decimals": 0, "label": "Yen japonés"},
    }

    # Zonas de envío (costos en MXN). "free_over": envío gratis desde ese subtotal.
    SHIPPING_ZONES = {
        "PICKUP": {"label": "Recoger en tienda (Tolcayuca, Hgo.)", "cost": 0, "free_over": None,
                   "days": "Listo en 1-2 días hábiles", "needs_address": False},
        "MX": {"label": "México – envío nacional", "cost": 150, "free_over": 900,
               "days": "3-5 días hábiles", "needs_address": True},
        "BR": {"label": "Brasil – envío internacional", "cost": 680, "free_over": None,
               "days": "8-15 días hábiles", "needs_address": True},
        "PT": {"label": "Portugal – envío internacional", "cost": 890, "free_over": None,
               "days": "10-18 días hábiles", "needs_address": True},
        "JP": {"label": "Japón – envío internacional", "cost": 990, "free_over": None,
               "days": "10-18 días hábiles", "needs_address": True},
    }

    PAYMENT_METHODS = {
        "tarjeta": "Tarjeta de crédito/débito (simulado)",
        "transferencia": "Transferencia bancaria",
        "tienda": "Pago al recoger en tienda",
    }

    GIFT_WRAP_PRICE = 45  # MXN
    LOW_STOCK_THRESHOLD = 10

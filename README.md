# Meu Bem · Tienda en línea (Flask)

Sitio web responsivo (computadora, tablet y celular) con carrito de compras para **Meu Bem**, chocolates rellenos
de café con Kahlúa y Amaretto hechos en Tolcayuca, Hidalgo. Basado en el *Plan de Exportación Meu Bem*.

## Cómo ejecutarlo (Visual Studio Code, Windows)

1. Abre la carpeta `MEU BEM` en VS Code y abre una terminal (`Ctrl + ñ`).
2. Solo la primera vez, crea el entorno e instala dependencias:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Cada vez que quieras verla:
   ```
   .venv\Scripts\activate
   python run.py
   ```
4. Abre **http://127.0.0.1:5000** en tu navegador.

La base de datos (`instance/meubem.db`, SQLite) se crea sola la primera vez con los productos de ejemplo,
el cupón `BEMVINDO10` y un usuario administrador. El correo y contraseña del administrador están en
`config.py` (`ADMIN_EMAIL` / `ADMIN_PASSWORD`); cámbialos antes de publicar. Para reiniciar todo,
borra la carpeta `instance/`.

## Qué incluye

**Tienda**
- Inicio, catálogo con filtros (edición, sabor, precio) y buscador.
- Ficha de producto con la ficha técnica del Plan (ingredientes, alérgenos, vida útil, conservación, origen…).
- Ediciones por destino: Brasil, Japón, Portugal, Hidalgo y colección clásica.
- Selector de moneda: MXN, BRL, USD, EUR y JPY (tipos de cambio de referencia en `config.py`).

**Carrito y compra**
- Carrito con cantidades, control de existencias y cupones de descuento.
- Checkout con zonas de envío (recoger en tienda, México, Brasil, Portugal, Japón), envoltura y mensaje de regalo,
  confirmación de mayoría de edad (los chocolates llevan licor) y aviso de privacidad.
- Folio de pedido, página de confirmación y rastreo por folio + correo.
- El pago es **simulado**: el pedido queda "Pendiente de pago".

**Cuentas**: registro, inicio de sesión e historial "Mis pedidos".

**Mayoristas (B2B)**: formulario para duty free, tiendas de recuerdos, cafeterías, hoteles y distribuidores.

**Panel de administración** (`/admin`): ventas, pedidos por estado, más vendidos, existencias bajas,
cambio de estado de pedidos (al cancelar se devuelve el inventario), alta/edición de productos,
solicitudes de mayoristas y cupones.

## Estructura

```
run.py                 # arranca el servidor
config.py              # monedas, envíos, métodos de pago, admin
meubem/
  __init__.py          # create_app()
  models.py            # Usuario, Producto, Pedido, Cupón, Mayorista
  helpers.py           # carrito en sesión, conversión de moneda
  seed.py              # datos de ejemplo
  routes/              # tienda, carrito, cuenta, paginas, admin
  templates/           # HTML (Jinja2)
  static/css, js, img
```

## Pendiente / datos por confirmar
- Precios, existencias, ingredientes, vida útil y costos de envío son **de ejemplo**.
- Las cajas son ilustraciones SVG; reemplázalas por fotos reales del producto.
- Conectar una pasarela de pago real (Mercado Pago, Stripe o PayPal) y envío de correos.
- Traducción al portugués para clientes de Brasil.

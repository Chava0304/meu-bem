# 🥚 Huevos de pascua de Riatashi (lista privada)

Este archivo NO se incluye en `meubem_web.zip`. Es solo para ti.

| # | Huevo | Cómo se activa | Dónde está el código |
|---|-------|----------------|----------------------|
| 1 | **La puerta secreta** | Entrar a `/riatashi` (no está enlazada en ningún menú) | `routes/paginas.py`, `templates/paginas/riatashi.html` |
| 2 | **El buscador sabe** | Buscar `riatashi` en el buscador de la tienda → lleva a la página secreta | `routes/tienda.py` |
| 3 | **El nombre mágico** | Escribir `riatashi` en el teclado en cualquier página (fuera de un campo de texto) | `static/js/huevos.js` |
| 4 | **La firma** | Dar 5 clics rápidos al `©` del pie de página → aparece "Riatashi estuvo aquí" y la luna del logo gira | `templates/base.html`, `huevos.js` |
| 5 | **Lluvia de chocolate** | Código Konami: ↑ ↑ ↓ ↓ ← → ← → B A | `huevos.js` |
| 6 | **Modo desarrollador** | Abrir la consola (F12): hay un mensaje firmado; escribir `riatashi()` lanza la lluvia | `huevos.js` |
| 7 | **El cupón del creador** | Cupón `RIATASHI` en el carrito → 5% de descuento con mensaje especial | `routes/carrito.py`, `seed.py` |

**Extras sin contador**
- Arte ASCII de la luna con tu firma en el código fuente de todas las páginas (clic derecho → *Ver código fuente*).
- `<meta name="author" content="Riatashi">` en todas las páginas.
- La página 404 dice: "Hasta Riatashi se perdió por aquí alguna vez".

**Notas**
- La página secreta lleva la cuenta de los huevos encontrados (x/7) y muestra un trofeo al completar los 7.
  El progreso se guarda solo en el navegador de cada persona.
- Si la tienda empieza a vender de verdad y no quieres regalar el 5%, desactiva el cupón `RIATASHI`
  en `/admin/cupones`.
- En el celular funcionan la firma, el buscador, la página secreta y el cupón; los de teclado y consola son para computadora.

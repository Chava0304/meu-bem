// Recalcula envío, envoltura y total en el checkout sin recargar la página.
(function () {
  const data = JSON.parse(document.getElementById("precios").textContent);
  const fmt = (v) =>
    data.symbol + v.toLocaleString("es-MX", {
      minimumFractionDigits: data.decimals, maximumFractionDigits: data.decimals,
    }) + " " + data.code;

  const zones = document.querySelectorAll('input[name="zona"]');
  const gift = document.getElementById("envoltura");
  const address = document.getElementById("address-fields");

  function update() {
    const sel = document.querySelector('input[name="zona"]:checked');
    const ship = sel ? data.zones[sel.value] : 0;
    const giftCost = gift.checked ? data.gift : 0;
    document.getElementById("js-shipping").textContent = ship === 0 ? "Gratis" : fmt(ship);
    document.getElementById("js-gift").textContent = giftCost ? fmt(giftCost) : "—";
    document.getElementById("js-total").textContent = fmt(data.base + ship + giftCost);
    const needs = sel && sel.dataset.needsAddress === "1";
    address.style.display = needs ? "" : "none";
    address.querySelectorAll("input").forEach((i) => (i.required = needs));
  }

  zones.forEach((z) => z.addEventListener("change", update));
  gift.addEventListener("change", update);
  update();
})();

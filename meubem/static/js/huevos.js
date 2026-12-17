/* 🥚 Huevos de pascua de Riatashi.
   Si estás leyendo esto: hola, colega curioso 🌙 */
(function () {
  "use strict";

  // ---------- logros (se guardan solo en el navegador de quien juega) ----------
  var KEY = "meubem_huevos";
  function getFound() {
    try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { return []; }
  }
  function mark(id) {
    var found = getFound();
    if (found.indexOf(id) === -1) {
      found.push(id);
      try { localStorage.setItem(KEY, JSON.stringify(found)); } catch (e) { /* modo privado */ }
      return true;
    }
    return false;
  }
  window.__meubemHuevos = { found: getFound, mark: mark };

  // ---------- utilidades visuales ----------
  function toast(msg) {
    var t = document.createElement("div");
    t.className = "egg-toast";
    t.textContent = msg;
    document.body.appendChild(t);
    requestAnimationFrame(function () { t.classList.add("show"); });
    setTimeout(function () {
      t.classList.remove("show");
      setTimeout(function () { t.remove(); }, 400);
    }, 3800);
  }

  function lluvia() {
    var items = ["🍫", "🌙", "☕", "🍫", "✨"];
    for (var i = 0; i < 45; i++) {
      var s = document.createElement("span");
      s.className = "egg-drop";
      s.textContent = items[i % items.length];
      s.style.left = Math.random() * 100 + "vw";
      s.style.fontSize = 18 + Math.random() * 22 + "px";
      s.style.animationDuration = 2.5 + Math.random() * 2.5 + "s";
      s.style.animationDelay = Math.random() * 1.2 + "s";
      document.body.appendChild(s);
      setTimeout(s.remove.bind(s), 6500);
    }
  }

  function logro(id, msg) {
    var nuevo = mark(id);
    toast(msg + (nuevo ? "  (" + getFound().length + "/7 huevos)" : ""));
  }

  // ---------- 1. mensaje en la consola ----------
  console.log(
    "%c🌙 Meu Bem %cchocolates rellenos",
    "font: 700 30px Georgia, serif; color: #c9a15b;",
    "font: 600 14px sans-serif; color: #7b6a5e;"
  );
  console.log(
    "%cDesarrollado con café ☕ y chocolate 🍫 por Riatashi.\n" +
      "Hay 7 huevos de pascua escondidos en esta tienda.\n" +
      "Pista de regalo: escribe  riatashi()  aquí en la consola.",
    "font: 13px sans-serif; color: #3b2418; line-height: 1.6;"
  );
  window.riatashi = function () {
    lluvia();
    logro("consola", "🖥️ Encontraste el huevo de la consola. Riatashi te saluda.");
    return "🌙 Meu bem, gracias por curiosear.";
  };

  // ---------- 2. código Konami  ↑ ↑ ↓ ↓ ← → ← → B A ----------
  var konami = ["arrowup", "arrowup", "arrowdown", "arrowdown", "arrowleft", "arrowright", "arrowleft", "arrowright", "b", "a"];
  var kPos = 0;
  // ---------- 3. escribir "riatashi" en cualquier parte de la página ----------
  var palabra = "riatashi";
  var buffer = "";

  document.addEventListener("keydown", function (e) {
    var tag = (e.target.tagName || "").toLowerCase();
    var key = (e.key || "").toLowerCase();

    kPos = key === konami[kPos] ? kPos + 1 : (key === konami[0] ? 1 : 0);
    if (kPos === konami.length) {
      kPos = 0;
      lluvia();
      logro("konami", "🍫 ¡Lluvia de chocolate! Cortesía de Riatashi.");
    }

    if (tag === "input" || tag === "textarea" || tag === "select") return;
    if (key.length === 1) {
      buffer = (buffer + key).slice(-palabra.length);
      if (buffer === palabra) {
        buffer = "";
        logro("palabra", "✨ Dijiste el nombre mágico… abriendo la puerta secreta.");
        setTimeout(function () { window.location.href = "/riatashi"; }, 1600);
      }
    }
  });

  // ---------- 4. la firma: 5 clics en el © del pie de página ----------
  var firma = document.getElementById("firma");
  if (firma) {
    var clics = 0, timer;
    firma.addEventListener("click", function () {
      clics++;
      clearTimeout(timer);
      timer = setTimeout(function () { clics = 0; }, 1500);
      if (clics === 5) {
        clics = 0;
        firma.textContent = "🌙 Riatashi estuvo aquí ·";
        firma.classList.add("revelada");
        document.querySelectorAll(".logo img").forEach(function (img) { img.classList.add("moon-spin"); });
        logro("firma", "🌙 Encontraste la firma del desarrollador.");
      }
    });
  }

  // ---------- 5 y 6. huevos que marca el servidor (búsqueda y cupón) ----------
  if (document.querySelector(".flash-egg")) {
    mark("cupon");
    lluvia();
  }

  // ---------- 7. la página secreta ----------
  var secreta = document.getElementById("pagina-secreta");
  if (secreta) {
    mark("pagina");
    if (/[?&]via=buscador/.test(window.location.search)) mark("buscador");
    var found = getFound();
    document.querySelectorAll("[data-huevo]").forEach(function (li) {
      if (found.indexOf(li.getAttribute("data-huevo")) !== -1) li.classList.add("encontrado");
    });
    var c = document.getElementById("contador-huevos");
    if (c) c.textContent = found.length;
    if (found.length >= 7) {
      document.getElementById("todos-los-huevos").hidden = false;
      lluvia();
    }
  }
})();

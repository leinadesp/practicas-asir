/* =====================================================================
   app.js  -  Versión 1.0
   Cinco detalles (el quinto es el buscador): botón «Copiar» en los bloques de código, panel lateral
   desplegable, filtro de prácticas en la portada y posición del panel lateral. Sin librerías.
   ===================================================================== */
(function () {
  // 1) Botón de copiar en cada bloque de código
  document.querySelectorAll(".codehilite").forEach(function (bloque) {
    var boton = document.createElement("button");
    boton.className = "copiar";
    boton.type = "button";
    boton.textContent = "Copiar";
    boton.addEventListener("click", function () {
      var texto = bloque.querySelector("pre").innerText;
      var hecho = function () {
        boton.textContent = "Copiado";
        setTimeout(function () { boton.textContent = "Copiar"; }, 1400);
      };
      if (navigator.clipboard) {
        navigator.clipboard.writeText(texto).then(hecho);
      } else {
        var t = document.createElement("textarea");
        t.value = texto; document.body.appendChild(t); t.select();
        document.execCommand("copy"); document.body.removeChild(t); hecho();
      }
    });
    bloque.appendChild(boton);
  });

  // 2) Panel lateral: cajón que se abre con el botón, se cierra al pulsar fuera,
  //    con Esc o al elegir una práctica
  var menu = document.querySelector(".menu");
  var velo = document.querySelector(".velo");
  var panel = document.querySelector(".lateral");
  // Cajón flotante: en móvil y en la portada. Si no, el panel empuja el contenido
  var flotante = function () {
    return window.matchMedia("(max-width: 860px)").matches || !panel || panel.classList.contains("flotante");
  };
  if (menu) {
    var abrir = function (si) {
      document.body.classList.toggle("menu-abierto", si);
      menu.setAttribute("aria-expanded", si ? "true" : "false");
      menu.querySelector(".icono").innerHTML = si ? "&#10005;" : "&#9776;";
      menu.querySelector(".txt").textContent = si ? "Cerrar" : "Prácticas";
      if (velo) velo.hidden = !(si && flotante());
      if (!flotante()) { try { localStorage.setItem("panel", si ? "1" : "0"); } catch (e) {} }
    };
    // Estado inicial (el script del principio de la página ya aplicó la clase)
    abrir(document.body.classList.contains("menu-abierto") && !flotante());
    if (flotante()) document.body.classList.remove("menu-abierto");
    menu.addEventListener("click", function () {
      abrir(!document.body.classList.contains("menu-abierto"));
    });
    if (velo) velo.addEventListener("click", function () { abrir(false); });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && flotante()) abrir(false);
    });
    document.querySelectorAll(".lateral a").forEach(function (a) {
      a.addEventListener("click", function () { if (flotante()) abrir(false); });
    });
  }

  // 4) El panel lateral conserva su posición al cambiar de práctica
  //    (cada práctica es una página nueva, así que se guarda el scroll)
  var lateral = document.querySelector(".lateral");
  if (lateral) {
    var CLAVE = "lateral-scroll";
    var guardar = function () {
      try { sessionStorage.setItem(CLAVE, String(lateral.scrollTop)); } catch (e) {}
    };
    var previo = null;
    try { previo = sessionStorage.getItem(CLAVE); } catch (e) {}
    if (previo !== null) {
      lateral.scrollTop = parseInt(previo, 10) || 0;
    } else {
      var actual = lateral.querySelector("li.actual");
      if (actual) lateral.scrollTop = Math.max(0, actual.offsetTop - 80);
    }
    lateral.addEventListener("scroll", guardar, { passive: true });
    lateral.querySelectorAll("a").forEach(function (a) { a.addEventListener("click", guardar); });
    window.addEventListener("pagehide", guardar);
  }

  // 3) Filtro de la portada
  var filtro = document.getElementById("filtro");
  if (filtro) {
    var tarjetas = document.querySelectorAll(".tarjeta");
    var vacio = document.querySelector(".vacio");
    filtro.addEventListener("input", function () {
      var q = filtro.value.trim().toLowerCase();
      var visibles = 0;
      tarjetas.forEach(function (t) {
        var ok = !q || t.textContent.toLowerCase().indexOf(q) !== -1;
        t.style.display = ok ? "" : "none";
        if (ok) visibles++;
      });
      if (vacio) vacio.style.display = visibles ? "none" : "block";
    });
  }

  // 5) Buscador en toda la web: carga buscador.json la primera vez que se usa
  var caja = document.getElementById("buscar");
  var lista = document.getElementById("resultados");
  if (caja && lista) {
    var datos = null, cargando = false, activo = -1, enlaces = [];
    var norm = function (t) {
      return t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
    };
    var cargar = function (despues) {
      if (datos) return despues();
      if (cargando) return;
      cargando = true;
      fetch("buscador.json").then(function (r) { return r.json(); }).then(function (d) {
        datos = d.map(function (e) { e.nt = norm(e.p + " " + e.s); e.nx = norm(e.x); return e; });
        despues();
      }).catch(function () {
        lista.hidden = false;
        lista.innerHTML = '<p class="sin">El buscador necesita abrir la web desde un servidor (no desde un archivo local).</p>';
      });
    };
    var esc = function (t) {
      return t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    };
    var resalta = function (t, palabras) {
      var r = esc(t), n = norm(t), marcas = [];
      palabras.forEach(function (p) {
        var i = n.indexOf(p);
        while (i !== -1) { marcas.push([i, i + p.length]); i = n.indexOf(p, i + p.length); }
      });
      marcas.sort(function (a, b) { return a[0] - b[0]; });
      var fusion = [];
      marcas.forEach(function (m) {
        var u = fusion[fusion.length - 1];
        if (u && m[0] <= u[1]) u[1] = Math.max(u[1], m[1]); else fusion.push(m.slice());
      });
      var salida = "", pos = 0;
      fusion.forEach(function (m) {
        salida += esc(t.slice(pos, m[0])) + "<mark>" + esc(t.slice(m[0], m[1])) + "</mark>";
        pos = m[1];
      });
      return salida + esc(t.slice(pos));
    };
    var trozo = function (e, palabras) {
      var n = e.nx, i = -1;
      for (var k = 0; k < palabras.length; k++) {
        var f = n.indexOf(palabras[k]);
        if (f !== -1 && (i === -1 || f < i)) i = f;
      }
      var ini = Math.max(0, (i === -1 ? 0 : i) - 50);
      var t = e.x.slice(ini, ini + 170);
      return (ini > 0 ? "… " : "") + t + (ini + 170 < e.x.length ? " …" : "");
    };
    var buscar = function () {
      var q = norm(caja.value.trim());
      activo = -1; enlaces = [];
      if (q.length < 2) { lista.hidden = true; lista.innerHTML = ""; return; }
      var palabras = q.split(/\s+/).filter(Boolean);
      var res = [];
      datos.forEach(function (e) {
        var punt = 0;
        for (var k = 0; k < palabras.length; k++) {
          var p = palabras[k], en_t = e.nt.indexOf(p) !== -1, en_x = e.nx.indexOf(p);
          if (!en_t && en_x === -1) return;
          punt += (en_t ? 10 : 0) + (en_x !== -1 ? 1 + Math.min(5, e.nx.split(p).length - 1) : 0);
        }
        if (norm(e.s).indexOf(q) !== -1) punt += 15;
        res.push([punt, e]);
      });
      res.sort(function (a, b) { return b[0] - a[0]; });
      lista.hidden = false;
      if (!res.length) { lista.innerHTML = '<p class="sin">Sin resultados para «' + esc(caja.value) + '».</p>'; return; }
      lista.innerHTML = res.slice(0, 12).map(function (r) {
        var e = r[1];
        return '<a href="' + e.u + '"><span class="pg">' + esc(e.p) + '</span>' +
               '<span class="sc">' + resalta(e.s || e.p, palabras) + '</span>' +
               '<span class="tz">' + resalta(trozo(e, palabras), palabras) + '</span></a>';
      }).join("") + (res.length > 12 ? '<p class="sin">' + res.length + ' resultados; se muestran los 12 mejores.</p>' : "");
      enlaces = Array.prototype.slice.call(lista.querySelectorAll("a"));
    };
    var mover = function (d) {
      if (!enlaces.length) return;
      if (activo >= 0) enlaces[activo].classList.remove("sel");
      activo = (activo + d + enlaces.length) % enlaces.length;
      enlaces[activo].classList.add("sel");
      enlaces[activo].scrollIntoView({ block: "nearest" });
    };
    caja.addEventListener("focus", function () { cargar(function () { if (caja.value) buscar(); }); });
    caja.addEventListener("input", function () { cargar(buscar); });
    caja.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown") { e.preventDefault(); mover(1); }
      else if (e.key === "ArrowUp") { e.preventDefault(); mover(-1); }
      else if (e.key === "Enter") { var a = enlaces[activo >= 0 ? activo : 0]; if (a) location.href = a.getAttribute("href"); }
      else if (e.key === "Escape") { lista.hidden = true; caja.blur(); }
    });
    document.addEventListener("keydown", function (e) {
      var t = (e.target.tagName || "").toLowerCase();
      if (e.key === "/" && t !== "input" && t !== "textarea") { e.preventDefault(); caja.focus(); caja.select(); }
    });
    document.addEventListener("click", function (e) {
      if (!e.target.closest(".buscar")) lista.hidden = true;
    });
    lista.addEventListener("click", function () { lista.hidden = true; });
  }
})();

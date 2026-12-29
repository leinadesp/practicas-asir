/* =====================================================================
   app.js  -  Versión 2.1   Sin librerías.
   v2.1 (29-12-2026): los diagramas se ven a tamaño legible y se pueden ampliar.
   1 copiar código, 2 tema claro/oscuro y diagramas, 3 cajón del índice,
   4 panel de parcheo de la portada, 5 buscador, 6 índice de la página, 7 repaso.
   ===================================================================== */
(function () {
  var $ = function (s, d) { return (d || document).querySelector(s); };
  var $$ = function (s, d) { return Array.prototype.slice.call((d || document).querySelectorAll(s)); };
  var raiz = document.documentElement;

  // 1) Copiar los bloques de código
  $$(".codehilite").forEach(function (bloque) {
    var boton = document.createElement("button");
    boton.className = "copiar"; boton.type = "button"; boton.textContent = "Copiar";
    boton.addEventListener("click", function () {
      var texto = $("pre", bloque).innerText;
      var hecho = function () { boton.textContent = "Copiado"; setTimeout(function () { boton.textContent = "Copiar"; }, 1400); };
      if (navigator.clipboard) return navigator.clipboard.writeText(texto).then(hecho);
      var t = document.createElement("textarea");
      t.value = texto; document.body.appendChild(t); t.select(); document.execCommand("copy"); t.remove(); hecho();
    });
    bloque.appendChild(boton);
  });

  // 2) Tema claro u oscuro (por defecto, el del sistema) y diagramas con sus colores
  var oscuro = function () {
    return raiz.dataset.tema ? raiz.dataset.tema === "oscuro" : matchMedia("(prefers-color-scheme: dark)").matches;
  };
  var diagramas = $$("pre.mermaid");
  diagramas.forEach(function (d) {
    d.dataset.fuente = d.textContent;
    // Un marco por diagrama, para que «Ampliar» no se mueva al desplazarlo
    var marco = document.createElement("div"), boton = document.createElement("button");
    marco.className = "diagrama"; d.parentNode.insertBefore(marco, d); marco.appendChild(d);
    boton.type = "button"; boton.className = "ampliar"; boton.textContent = "Ampliar"; boton.hidden = true;
    boton.addEventListener("click", function () { ampliar(d); }); marco.appendChild(boton);
  });
  // Tamaño natural: letra de 16 px. Se reduce hasta CABE para que quepa entero;
  // si haría falta más, se queda en MINIMO y se desplaza de lado
  var CABE = 0.75, MINIMO = 0.85;
  var ancho = function (d) { var v = $("svg", d); return v && v.viewBox.baseVal ? v.viewBox.baseVal.width : 0; };
  var hueco = function (d) { var e = getComputedStyle(d); return d.clientWidth - parseFloat(e.paddingLeft) - parseFloat(e.paddingRight); };
  var escala = function (d) {
    var v = $("svg", d), w = ancho(d);
    if (!w) return;
    v.style.maxWidth = "none"; v.style.height = "auto";
    var k = Math.min(1, hueco(d) / w);
    v.style.width = Math.floor(w * (k < CABE ? MINIMO : k)) + "px";
    d.nextSibling.hidden = false;
  };
  var pinta = function (lista) {
    lista.forEach(function (x) { x[0].removeAttribute("data-processed"); x[0].textContent = x[1]; });
    return mermaid.run({ nodes: lista.map(function (x) { return x[0]; }), suppressErrors: true });
  };
  var visor = null;
  var ampliar = function (d) {
    if (!visor) {
      visor = document.createElement("dialog"); visor.className = "visor"; visor.setAttribute("aria-label", "Diagrama ampliado");
      visor.innerHTML = '<button type="button">Cerrar</button><div class="lienzo"></div>';
      $("button", visor).addEventListener("click", function () { visor.close(); });
      visor.addEventListener("click", function (e) { if (e.target === visor) visor.close(); });
      visor.addEventListener("close", function () { $(".lienzo", visor).textContent = ""; });
      document.body.appendChild(visor);
    }
    var c = $("svg", d).cloneNode(true), l = $(".lienzo", visor), v = c.viewBox.baseVal;
    l.replaceChildren(c); visor.showModal();
    // Llena la pantalla, entre el tamaño natural y el doble
    var k = Math.min((l.clientWidth - 48) / v.width, (l.clientHeight - 48) / v.height);
    c.style.maxWidth = "none"; c.style.height = "auto"; c.style.width = Math.round(v.width * Math.max(1, Math.min(2, k))) + "px";
  };
  var dibujar = function () {
    if (!diagramas.length || !window.mermaid) return;
    var o = oscuro(), tinta = o ? "#e3eaed" : "#17222b", caja = o ? "#2d3b45" : "#e5ebee", borde = o ? "#7f929e" : "#52616c", fondo = o ? "#222e37" : "#ffffff";
    mermaid.initialize({ startOnLoad: false, theme: "base", securityLevel: "loose", themeVariables: {
      darkMode: o, background: fondo, primaryColor: caja, primaryTextColor: tinta, primaryBorderColor: borde, lineColor: borde,
      secondaryColor: fondo, tertiaryColor: fondo, clusterBkg: fondo, clusterBorder: borde, edgeLabelBackground: fondo,
      noteBkgColor: o ? "#4a4120" : "#fbeebb", noteTextColor: tinta, noteBorderColor: borde, actorBkg: caja, actorBorder: borde, actorTextColor: tinta,
      signalColor: borde, signalTextColor: tinta, labelBoxBkgColor: caja, labelTextColor: tinta, textColor: tinta, titleColor: tinta,
      fontFamily: "Archivo, Segoe UI, sans-serif" } });
    // Los horizontales que no caben se dibujan de arriba abajo; se queda la forma que se lea más grande
    pinta(diagramas.map(function (d) { return [d, d.dataset.fuente]; })).then(function () {
      var girar = diagramas.filter(function (d) {
        d.dataset.w = ancho(d); return /^\s*(flowchart|graph) LR/.test(d.dataset.fuente) && ancho(d) > hueco(d);
      });
      if (!girar.length) return;
      return pinta(girar.map(function (d) { return [d, d.dataset.fuente.replace(/(flowchart|graph) LR/, "$1 TB")]; })).then(function () {
        var volver = girar.filter(function (d) { return ancho(d) >= +d.dataset.w; });
        if (volver.length) return pinta(volver.map(function (d) { return [d, d.dataset.fuente]; }));
      });
    }).then(function () { diagramas.forEach(escala); });
  };
  var previo = innerWidth, espera;
  addEventListener("resize", function () {
    if (innerWidth === previo) return;
    previo = innerWidth; clearTimeout(espera); espera = setTimeout(dibujar, 250);
  });
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(dibujar);
  $(".tema").addEventListener("click", function () {
    raiz.dataset.tema = oscuro() ? "claro" : "oscuro";
    try { localStorage.setItem("tema", raiz.dataset.tema); } catch (e) {}
    dibujar();
  });

  // 3) Índice: cajón en pantallas estrechas; siempre conserva su posición
  var menu = $(".menu"), velo = $(".velo"), indice = $(".indice");
  var abrir = function (si) {
    document.body.classList.toggle("menu-abierto", si);
    menu.setAttribute("aria-expanded", si); menu.textContent = si ? "Cerrar" : "Índice"; velo.hidden = !si;
  };
  if (indice) {
    menu.addEventListener("click", function () { abrir(!document.body.classList.contains("menu-abierto")); });
    velo.addEventListener("click", function () { abrir(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") abrir(false); });
    matchMedia("(min-width: 961px)").addEventListener("change", function () { abrir(false); });
    var act = $("a[aria-current]", indice), pos = null;
    try { pos = sessionStorage.getItem("indice"); } catch (e) {}
    if (pos !== null) indice.scrollTop = +pos; else if (act) indice.scrollTop = Math.max(0, act.offsetTop - 200);
    addEventListener("pagehide", function () { try { sessionStorage.setItem("indice", indice.scrollTop); } catch (e) {} });
  } else { menu.hidden = true; menu.style.display = "none"; }

  // 4) Panel de parcheo: un cable de cada puerto a su tema. Al elegir uno, solo quedan los suyos.
  //    En la página de segundo no hay panel: los mismos botones filtran la lista
  var panel = $("#panel"), tomas = $$(".toma");
  if (tomas.length) {
    var svg = panel && $(".cables", panel), puertos = $$(".puerto");
    var filas = $$(".filas li"), rotulo = $(".rotulo"), cuenta = $(".practicas .cuenta"), elegido = "", texto = rotulo ? rotulo.dataset.defecto : "";
    var cables = function () {
      if (!panel) return;
      var b = panel.getBoundingClientRect(), h = "", usos = {};
      var pares = [];
      puertos.forEach(function (p) {
        var t = elegido || p.dataset.temas.split(" ")[0];
        if (p.dataset.temas.split(" ").indexOf(t) !== -1) { pares.push([p, t]); usos[t] = (usos[t] || 0) + 1; }
      });
      var va = {};
      pares.forEach(function (x) {
        var t = x[1], r = $(".clavija", x[0]).getBoundingClientRect(), d = $('[data-tema="' + t + '"]', panel).getBoundingClientRect();
        var n = va[t] = (va[t] || 0) + 1, sep = Math.min(13, (d.width - 20) / usos[t]);
        var x1 = r.left + r.width / 2 - b.left - 1, y1 = r.bottom - b.top - 6;
        var x2 = d.left + d.width / 2 - b.left - 1 + (n - (usos[t] + 1) / 2) * sep, y2 = d.top - b.top + 1;
        var c = "M" + x1 + " " + y1 + "C" + x1 + " " + (y1 + 95) + " " + x2 + " " + (y2 - 80) + " " + x2 + " " + y2;
        h += '<path class="sombra" d="' + c + '"/><path style="stroke:var(--c-' + t + ')" d="' + c + '"/>';
      });
      svg.innerHTML = h;
    };
    var elegir = function (t) {
      elegido = t; var n = 0;
      tomas.forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.tema === t); });
      puertos.forEach(function (p) {
        var ts = p.dataset.temas.split(" "), si = !t || ts.indexOf(t) !== -1;
        p.classList.toggle("apagado", !si);
        p.className = p.className.replace(/t-\w+/, "t-" + (t && si ? t : ts[0]));
      });
      filas.forEach(function (f) { var si = !t || f.dataset.temas.split(" ").indexOf(t) !== -1; f.hidden = !si; n += si; });
      if (panel) n = puertos.filter(function (p) { return !p.classList.contains("apagado"); }).length;
      var nombre = t ? $('[data-tema="' + t + '"]').firstChild.textContent.trim() : "";
      if (cuenta) cuenta.textContent = n + (n === 1 ? " práctica" : " prácticas") + (t ? " de " + nombre : "");
      if (!panel) return;
      texto = t ? nombre + ": " + n + (n === 1 ? " práctica" : " prácticas") + ". Pulsa otra vez para verlas todas." : rotulo.dataset.defecto;
      rotulo.textContent = texto; cables();
    };
    tomas.forEach(function (b) { b.addEventListener("click", function () { elegir(elegido === b.dataset.tema ? "" : b.dataset.tema); }); });
    puertos.forEach(function (p) {
      ["mouseenter", "focus"].forEach(function (e) { p.addEventListener(e, function () { rotulo.textContent = p.dataset.titulo; }); });
      ["mouseleave", "blur"].forEach(function (e) { p.addEventListener(e, function () { rotulo.textContent = texto; }); });
    });
    if (panel) new ResizeObserver(cables).observe(panel);
    if (panel && document.fonts) document.fonts.ready.then(cables);
  }

  // 5) Buscador en toda la web: el índice está en buscador.js
  var caja = document.getElementById("buscar");
  var lista = document.getElementById("resultados");
  if (caja && lista) {
    var datos = null, activo = -1, enlaces = [];
    var norm = function (t) {
      return t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
    };
    var cargar = function (despues) {
      if (datos) return despues();
      datos = (window.INDICE || []).map(function (e) { e.nt = norm(e.p + " " + e.s); e.nx = norm(e.x); return e; });
      despues();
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
        return '<a href="' + raiz.dataset.raiz + e.u + '"><span class="pg">' + esc(e.p) + '</span>' +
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
      if (e.key === "/" && t !== "input" && t !== "textarea" && t !== "select") { e.preventDefault(); caja.focus(); caja.select(); }
    });
    document.addEventListener("click", function (e) {
      if (!e.target.closest(".buscar")) lista.hidden = true;
    });
    lista.addEventListener("click", function () { lista.hidden = true; });
  }

  // 6) «En esta página»: marca la sección que se está leyendo
  var enlacesToc = $$(".toc a");
  if (enlacesToc.length) {
    var cab = enlacesToc.map(function (a) { return document.getElementById(decodeURIComponent(a.hash.slice(1))); });
    var marcar = function () {
      var k = 0;
      cab.forEach(function (h, i) { if (h && h.getBoundingClientRect().top < 140) k = i; });
      enlacesToc.forEach(function (a, i) { a.classList.toggle("activo", i === k); });
    };
    addEventListener("scroll", marcar, { passive: true }); marcar();
  }

  // 7) Repaso
  var de = $("#de");
  if (de) {
    var ol = $(".preguntas"), todas = $$("li", ol), cta = $(".repaso .cuenta");
    var pintar = function (azar) {
      var l = todas.filter(function (q) { return !de.value || q.dataset.de === de.value; });
      if (azar) {
        for (var i = l.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = l[i]; l[i] = l[j]; l[j] = t; }
        l = l.slice(0, 10);
      }
      l.forEach(function (q) { $("details", q).open = false; });
      ol.replaceChildren.apply(ol, l);
      cta.textContent = l.length + (l.length === 1 ? " pregunta" : " preguntas") + (azar ? " al azar" : "");
    };
    de.addEventListener("change", function () { pintar(false); });
    $("#diez").addEventListener("click", function () { pintar(true); });
    $("#todas").addEventListener("click", function () { de.value = ""; pintar(false); });
  }

  // 8) Pregunta de muestra de la portada: una al azar, y «Otra pregunta»
  var otra = $("#otra");
  if (otra) {
    var lote = $$(".muestra li"), va = 0;
    var cambiar = function () {
      var n = Math.floor(Math.random() * (lote.length - 1));
      if (n >= va) n++;
      va = n;
      lote.forEach(function (l, i) { l.hidden = i !== va; $("details", l).open = false; });
    };
    otra.addEventListener("click", cambiar); cambiar();
  }

  // Al imprimir se abren las respuestas
  addEventListener("beforeprint", function () { $$(".pregunta").forEach(function (d) { d.open = true; }); });
})();

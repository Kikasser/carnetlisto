(function () {
  "use strict";
  var CL = window.CL, D = window.CL_DATA, app = document.getElementById("app");
  if (!app || !CL) return;
  var esc = CL.esc;
  var shuffle = function (a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; };
  // Track displayed questions, so abandoning a test never consumes unseen items.
  var sessionCounts = {};
  function exposureCounts(cert) {
    var key = CL.profile.key('cl_rotation_v1:' + cert);
    try {
      var counts = JSON.parse(CL.ls.get(key) || 'null');
      if (counts && typeof counts === 'object' && !Array.isArray(counts)) sessionCounts[key] = counts;
    } catch (e) {}
    return {key: key, counts: sessionCounts[key] || (sessionCounts[key] = {})};
  }
  function rotatingSample(pool, cert, size) {
    var counts = exposureCounts(cert).counts;
    return shuffle(pool).sort(function (left, right) {
      return (counts[left.id] || 0) - (counts[right.id] || 0);
    }).slice(0, size);
  }
  function markDisplayed(item) {
    if (item.displayed || run.mode !== "sim") return;
    var state = exposureCounts(run.cert);
    state.counts[item.q.id] = (state.counts[item.q.id] || 0) + 1;
    CL.ls.set(state.key, JSON.stringify(state.counts));
    item.displayed = true;
  }
  var run = null, timerId = null;
  var certName = function (c) { return CL.profile.info(c).name; };
  var inCert = function (c) { return D.questions.filter(function (q) { return CL.block[q.b].cert === c && CL.inScope(q); }); };
  var fmtT = function (s) { return Math.floor(s / 60) + ":" + ("0" + (s % 60)).slice(-2); };
  var bt = function (txt, id, cls) { return '<button class="btn ' + (cls || "") + '" id="' + id + '">' + txt + "</button>"; };

  function setTitle(t) { document.title = t + " · CarnetListo"; }
  function focusMain() { var h = app.querySelector("h1"); if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); } window.scrollTo(0, 0); }

  /* ------------------------------------------------ pantallas */
  function home() {
    stopTimer(); setTitle("Elegir test");
    var certs = CL.profile.certs(), co = CL.profile.country();
    if (!certs.length) return unavailable();
    app.innerHTML = '<h1>¿Qué quieres practicar?</h1><p class="lead">' + (co ? "Tu perfil: " + esc(co.name) + ". " : "") + 'Elige una certificación. Después podrás escoger un bloque, un simulacro o repasar lo que tienes pendiente.</p><div class="picker">' +
      certs.map(function (c) { return '<a class="pick ' + c + '" href="#' + c + '"><b>' + esc(certName(c)) + "</b><span>" + inCert(c).length + " preguntas</span></a>"; }).join("") + "</div>";
    focusMain();
  }

  function unavailable() {
    stopTimer(); setTitle("No disponible");
    var co = CL.profile.country();
    app.innerHTML = '<h1>Este test no está disponible con tu perfil</h1><p class="lead">' + (co ? "Tu perfil es «" + esc(co.name) + "». " : "") + 'Este contenido usa normativa que no te aplica o todavía no tenemos tests para tu país.</p>' +
      '<div class="btns"><a class="btn" href="' + CL.u.perfil + '">Cambiar país o carnet</a><a class="btn ghost" href="' + CL.u.paises + '">Qué cubrimos en cada país</a></div>';
    focusMain();
  }

  function certHome(c) {
    if (!inCert(c).length) return unavailable();
    stopTimer(); setTitle("Test " + certName(c));
    var qs = inCert(c), seen = qs.filter(function (q) { return CL.store.all()[q.id]; }).length;
    var due = qs.filter(function (q) { return CL.store.all()[q.id] && CL.store.due(q.id); }).length;
    var wrong = qs.filter(function (q) { return CL.store.state(q.id) === "wrong"; }).length;
    var blocks = D.blocks.filter(function (b) { return b.cert === c && CL.inScope(b); });
    app.innerHTML = '<p class="crumbs"><a href="#">Elegir test</a></p><h1>' + esc(certName(c)) + '</h1><p class="lead">Tests de 10 preguntas por bloque. Con respuesta y explicación al momento.</p><div class="picker">' +
      blocks.map(function (b) { var n = qs.filter(function (q) { return q.b === b.id; }).length; return '<a class="pick ' + c + '" href="#' + b.id + '"><b>' + esc(b.name) + "</b><span>" + n + " preguntas</span></a>"; }).join("") + "</div>" +
      '<h2>Otras formas de practicar</h2><div class="picker">' +
      '<a class="pick ' + c + '" href="#' + c + '-simulacro"><b>Simulacro mixto</b><span>' + Math.min(30, qs.length) + " preguntas de todos los bloques. Sin ver la respuesta hasta el final.</span></a>" +
      '<a class="pick ' + c + '" href="#' + c + '-repaso"><b>Repaso inteligente</b><span>' + (seen ? due + " pendientes de repasar hoy" : "Empieza con preguntas nuevas") + "</span></a>" +
      (wrong ? '<a class="pick ' + c + '" href="#' + c + '-falladas"><b>Solo las falladas</b><span>' + wrong + " preguntas</span></a>" : "") + "</div>";
    focusMain();
  }

  function start(mode, list, title, cert) {
    run = { mode: mode, list: list.map(function (q) { var o = q.o.map(function (_, i) { return i; });
      if (mode === "sim" && cert === "pb") {
        o = [q.a].concat(shuffle(o.filter(function (i) { return i !== q.a; })).slice(0, 2));
      }
      o = shuffle(o); return { q: q, order: o, pick: null }; }), i: 0, t0: Date.now(), title: title, cert: cert };
    setTitle(title); question();
    if (mode === "sim") { stopTimer(); timerId = setInterval(tick, 1000); }
  }
  function stopTimer() { if (timerId) { clearInterval(timerId); timerId = null; } }
  function tick() { var t = document.getElementById("timer"); if (t) t.textContent = fmtT(Math.floor((Date.now() - run.t0) / 1000)); }

  function dashes() {
    return '<div class="dashes" aria-hidden="true">' + run.list.map(function (it, n) {
      var c = n === run.i ? "cur" : it.done ? (it.ok ? "ok" : "bad") : it.pick !== null ? "sel" : "";
      return '<i class="' + c + '"></i>';
    }).join("") + "</div>";
  }

  // Schematic study diagrams, keyed to the official catalogue entry.
  function diagram(q) {
    var match = /^es-b-rgc-visual-(\d+)-/.exec(q.id);
    if (!match) return "";
    var code = match[1], red = "#c31128";
    var circle = '<circle cx="60" cy="60" r="52" stroke="'+red+'" stroke-width="12" fill="white"/>';
    var diamond = '<path d="M60 2L118 60 60 118 2 60Z" fill="white" stroke="#191919"/><path d="M60 15L105 60 60 105 15 60Z" fill="#ffcf19" stroke="#191919"/>';
    var bar = '<path d="M20 100L100 20" stroke="#171717" stroke-width="9"/>';
    var signs = {
      1: ['Triángulo invertido blanco con borde rojo','<path d="M9 15H111L60 105Z" fill="white" stroke="'+red+'" stroke-width="12" stroke-linejoin="round"/>'],
      2: ['Octógono rojo con la palabra STOP','<path d="M37 5H83L115 37V83L83 115H37L5 83V37Z" stroke="white" stroke-width="5" fill="'+red+'"/><text x="60" y="71" font-size="32" fill="white">STOP</text>'],
      3: ['Rombo amarillo con borde blanco',diamond],
      4: ['Rombo amarillo con borde blanco y franja diagonal negra',diamond+bar],
      100: ['Disco blanco con borde rojo',circle],
      101: ['Disco rojo con barra horizontal blanca','<circle cx="60" cy="60" r="57" fill="'+red+'"/><path stroke="white" stroke-width="19" d="M20 60H100"/>'],
      201: ['Disco de borde rojo con inscripción 2,5 t',circle+'<text x="60" y="70">2,5 t</text>'],
      204: ['Disco de borde rojo con inscripción 2 m',circle+'<text x="60" y="70">2 m</text>'],
      205: ['Disco de borde rojo con inscripción 2,5 m entre dos triángulos verticales',circle+'<path d="M49 14H71L60 32Z M49 106H71L60 88Z"/><text x="60" y="69" font-size="28">2,5 m</text>']
    };
    var s = signs[code];
    return s ? '<svg role="img" aria-label="'+esc(s[0])+'" viewBox="0 0 120 120" width="116" height="116" style="display:block;margin:12px auto;filter:drop-shadow(0 2px 3px #0003)" fill="#111" font-family="Arial,sans-serif" font-size="30" font-weight="bold" text-anchor="middle">'+s[1]+'</svg>' : '';
  }
  function question() {
    var it = run.list[run.i], q = it.q, sim = run.mode === "sim", last = run.i === run.list.length - 1;
    markDisplayed(it);
    app.innerHTML = dashes() +
      '<p class="meta">' + esc(run.title) + " · pregunta " + (run.i + 1) + " de " + run.list.length + (run.title === CL.block[q.b].name ? "" : " · " + esc(CL.block[q.b].short)) + (sim ? ' · <span class="timer" id="timer">' + fmtT(Math.floor((Date.now() - run.t0) / 1000)) + "</span>" : "") + "</p>" +
      diagram(q) + '<h1 class="qtext">' + esc(q.q) + '</h1><div class="opts" role="group" aria-label="Respuestas">' +
      it.order.map(function (oi, n) {
        return '<button class="opt" data-i="' + oi + '" aria-keyshortcuts="' + (n + 1) + '"><span class="k">' + "ABCD"[n] + "</span><span>" + esc(q.o[oi]) + '</span><span class="mark"></span></button>';
      }).join("") + '</div><div id="fb" aria-live="polite"></div><div class="bar-actions"><a class="small" href="#' + run.cert + '">Salir al menú</a>' +
      (sim ? bt(last ? "Terminar y corregir" : "Siguiente pregunta", "next") : "") + "</div>";
    var next = document.getElementById("next");
    if (next && sim) next.disabled = it.pick === null;
    var btns = Array.prototype.slice.call(app.querySelectorAll(".opt"));
    btns.forEach(function (b) { b.addEventListener("click", function () { choose(+b.dataset.i, btns); }); });
    if (sim && it.pick !== null) { btns.forEach(function (b) { if (+b.dataset.i === it.pick) b.classList.add("sel"); }); }
    if (next) next.addEventListener("click", advance);
    window.scrollTo(0, 0);
  }

  function choose(i, btns) {
    var it = run.list[run.i], q = it.q;
    if (run.mode === "sim") {
      it.pick = i;
      btns.forEach(function (b) { b.classList.toggle("sel", +b.dataset.i === i); });
      var n = document.getElementById("next"); if (n) n.disabled = false;
      return;
    }
    if (it.done) return;
    it.pick = i; it.done = true; it.ok = i === q.a;
    CL.store.rec(q.id, it.ok);
    btns.forEach(function (b) {
      b.disabled = true;
      var bi = +b.dataset.i, mk = b.querySelector(".mark");
      if (bi === q.a) { b.classList.add("ok"); mk.textContent = "Correcta"; }
      else if (bi === i) { b.classList.add("bad"); mk.textContent = "Tu respuesta"; }
      else b.classList.add("dim");
    });
    var last = run.i === run.list.length - 1;
    document.getElementById("fb").innerHTML = '<div class="expl' + (it.ok ? "" : " is-bad") + '"><p><strong>' + (it.ok ? "Correcto." : "No es esa.") + "</strong> " + esc(q.e) + '</p><p class="src">' + CL.srcHTML(q) + CL.errLink(q) + "</p></div>" + bt(last ? "Ver resultado" : "Siguiente pregunta", "next");
    var n = document.getElementById("next"); n.addEventListener("click", advance); n.focus();
    var d = app.querySelectorAll(".dashes i")[run.i]; if (d) d.className = it.ok ? "ok" : "bad";
  }

  function advance() { if (run.i < run.list.length - 1) { run.i++; question(); } else finish(); }

  function finish() {
    stopTimer();
    var sim = run.mode === "sim", secs = Math.floor((Date.now() - run.t0) / 1000);
    run.list.forEach(function (it) { if (sim) { it.done = true; it.ok = it.pick === it.q.a; CL.store.rec(it.q.id, it.ok); } });
    var ok = run.list.filter(function (it) { return it.ok; }).length, tot = run.list.length;
    var by = {};
    run.list.forEach(function (it) { var b = it.q.b; by[b] = by[b] || [0, 0]; by[b][1]++; if (it.ok) by[b][0]++; });
    var wrong = run.list.filter(function (it) { return !it.ok; });
    var pct = Math.round(100 * ok / tot);
    setTitle("Resultado");
    app.innerHTML = '<p class="crumbs">' + esc(run.title) + '</p><h1>Resultado</h1><div class="score"><b>' + ok + " de " + tot + "</b><span>" + pct + " % de aciertos" + (sim ? " · " + fmtT(secs) : "") + "</span></div>" +
      '<p>' + (wrong.length ? "Repasa abajo las " + wrong.length + (wrong.length === 1 ? " pregunta fallada" : " preguntas falladas") + ", con la norma de la que sale cada una." : "Sin fallos. Cada acierto sube la pregunta de caja y tardará más en volver a salir.") + "</p>" +
      '<ul class="brk">' + Object.keys(by).map(function (b) { var v = by[b], p = Math.round(100 * v[0] / v[1]); return '<li style="--c:var(--' + CL.block[b].cert + ')"><span>' + esc(CL.block[b].name) + "</span><b>" + v[0] + "/" + v[1] + '</b><span class="t"><i style="width:' + p + '%"></i></span></li>'; }).join("") + "</ul>" +
      '<p class="small">' + CL.days.line() + ".</p>" +
      '<div class="btns">' + bt("Repetir con otras preguntas", "again") + '<a class="btn ghost" href="' + CL.u.progreso + '">Ver mi disco de dominio</a><a class="btn ghost" href="#' + run.cert + '">Otro test</a></div>' +
      '<div class="ad" data-slot="results"></div>' +
      (wrong.length ? '<h2>Preguntas para repasar</h2><ol class="review">' + wrong.map(function (it) {
        var q = it.q;
        return "<li>" + diagram(q) + "<h3>" + esc(q.q) + "</h3>" + (it.pick !== null ? '<p class="you">Tu respuesta: ' + esc(q.o[it.pick]) + "</p>" : '<p class="you">Sin responder</p>') + '<p class="right">Correcta: ' + esc(q.o[q.a]) + "</p><p>" + esc(q.e) + '</p><p class="small">' + CL.srcHTML(q) + CL.errLink(q) + "</p></li>";
      }).join("") + "</ol>" : "");
    document.getElementById("again").addEventListener("click", function () { route(true); });
    CL.ads.scan(app);
    focusMain();
  }

  /* ------------------------------------------------ selección de preguntas */
  function pickRepaso(c) {
    var qs = inCert(c);
    var due = shuffle(qs.filter(function (q) { return CL.store.all()[q.id] && CL.store.due(q.id); }));
    var fresh = shuffle(qs.filter(function (q) { return !CL.store.all()[q.id]; }));
    var rest = shuffle(qs.filter(function (q) { return CL.store.all()[q.id] && !CL.store.due(q.id); }));
    return due.concat(fresh, rest).slice(0, 10);
  }

  function route() {
    var h = decodeURIComponent(location.hash.slice(1)), m;
    if (!h) return home();
    if ((m = h.match(/^(pb|cap)-serie-([1-9]\d*)$/))) {
      var step = m[1] === "pb" ? 30 : 20;
      var series = D.questions.filter(function(q) { return CL.block[q.b].cert === m[1]; });
      var part = series.slice((Number(m[2])-1)*step, Number(m[2])*step);
      if (!part.length) return unavailable();
      return start("pra", part, certName(m[1]) + " · Test " + m[2], m[1]);
    }
    if (Object.prototype.hasOwnProperty.call(D.certs, h)) return certHome(h);
    if (CL.block[h]) { var b = CL.block[h]; if (!CL.inScope(b)) return unavailable(); return start("pra", shuffle(D.questions.filter(function (q) { return q.b === h; })).slice(0, 10), b.name, b.cert); }
    if ((m = h.match(/^(\w+)-(simulacro|repaso|falladas)$/)) && D.certs[m[1]]) {
      var c = m[1], qs = inCert(c);
      if (!qs.length) return unavailable();
      if (m[2] === "simulacro") return start("sim", rotatingSample(qs, c, 30), "Simulacro " + certName(c), c);
      if (m[2] === "repaso") return start("pra", pickRepaso(c), "Repaso " + certName(c), c);
      var w = shuffle(qs.filter(function (q) { return CL.store.state(q.id) === "wrong"; })).slice(0, 10);
      if (!w.length) return certHome(c);
      return start("pra", w, "Falladas " + certName(c), c);
    }
    home();
  }

  document.addEventListener("keydown", function (e) {
    if (!run || e.metaKey || e.ctrlKey || e.altKey) return;
    var k = e.key.toLowerCase(), idx = "1234".indexOf(k);
    if (idx < 0) idx = "abcd".indexOf(k);
    var btns = app.querySelectorAll(".opt");
    if (idx > -1 && btns[idx] && !btns[idx].disabled) { btns[idx].click(); return; }
    if ((k === "enter" || k === "arrowright") && document.activeElement && document.activeElement.tagName !== "BUTTON" && document.activeElement.tagName !== "A") {
      var n = document.getElementById("next"); if (n && !n.disabled) n.click();
    }
  });
  window.addEventListener("hashchange", function () { run = null; route(); });
  route();
})();

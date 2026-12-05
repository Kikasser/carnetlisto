(function () {
  "use strict";
  var CL = window.CL, D = window.CL_DATA, app = document.getElementById("app");
  if (!app || !CL) return;
  var esc = CL.esc;
  var shuffle = function (a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; };
  var run = null, timerId = null;
  var certName = function (c) { return CL.profile.info(c).name; };
  var inCert = function (c) { return D.questions.filter(function (q) { return CL.block[q.b].cert === c && CL.inScope(q); }); };
  var fmtT = function (s) { return Math.floor(s / 60) + ":" + ("0" + (s % 60)).slice(-2); };
  var bt = function (txt, id, cls) { return '<button class="btn ' + (cls || "") + '" id="' + id + '">' + txt + "</button>"; };

  function setTitle(t) { document.title = t + " · CarnetListo"; }
  function focusMain() { var h = app.querySelector("h1"); if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); } window.scrollTo(0, 0); }

  /* ------------------------------------------------ pantallas */
  function home() {
    stopTimer(); setTitle("Velg test");
    var certs = CL.profile.certs(), co = CL.profile.country();
    if (!certs.length) return unavailable();
    app.innerHTML = "<h1>Hva ønsker du å øve?</h1><p class=\"lead\">" + (co ? "Din profil er: " + esc(co.name) + ". " : "") + "Velg en sertifisering. Deretter kan du velge en blokke, en simulakre eller se hva du har i gang.</p><div class=\"picker\">" +
      certs.map(function (c) { return '<a class="pick ' + c + '" href="#' + c + '"><b>' + esc(certName(c)) + "</b><span>" + inCert(c).length + " spørsmål</span></a>"; }).join("") + "</div>";
    focusMain();
  }

  function unavailable() {
    stopTimer(); setTitle("Ikke tilgjengelig");
    var co = CL.profile.country();
    app.innerHTML = "<h1>Denne testen er ikke tilgjengelig med din profil</h1><p class=\"lead\">" + (co ? "Profilen din er «" + esc(co.name) + "». " : "") + "Dette innholdet bruker lovgivning som ikke gjelder for deg, eller vi har ennå ingen tester for ditt land.</p>" +
      '<div class="btns"><a class="btn" href="' + CL.u.perfil + "\">Endre land eller førerkort</a><a class=\"btn ghost\" href=\"" + CL.u.paises + "\">Landsdekning</a></div>";
    focusMain();
  }

  function certHome(c) {
    if (!inCert(c).length) return unavailable();
    stopTimer(); setTitle("Testet " + certName(c));
    var qs = inCert(c), seen = qs.filter(function (q) { return CL.store.all()[q.id]; }).length;
    var due = qs.filter(function (q) { return CL.store.all()[q.id] && CL.store.due(q.id); }).length;
    var wrong = qs.filter(function (q) { return CL.store.state(q.id) === "wrong"; }).length;
    var blocks = D.blocks.filter(function (b) { return b.cert === c && CL.inScope(b); });
    app.innerHTML = "<p class=\"crumbs\"><a href=\"#\">Velg test</a></p><h1>" + esc(certName(c)) + "</h1><p class=\"lead\">Test av 10 spørsmål per blokke. med svar og forklaring på øyeblikket.</p><div class=\"picker\">" +
      blocks.map(function (b) { var n = qs.filter(function (q) { return q.b === b.id; }).length; return '<a class="pick ' + c + '" href="#' + b.id + '"><b>' + esc(b.name) + "</b><span>" + n + " spørsmål</span></a>"; }).join("") + "</div>" +
      "<h2>Andre måter å praktisere</h2><div class=\"picker\">" +
      '<a class="pick ' + c + '" href="#' + c + "-simulacro\"><b>Prøveeksamen</b><span>" + Math.min(30, qs.length) + " Spørsmål fra alle blokker. uten å se svaret til slutten.</span></a>" +
      '<a class="pick ' + c + '" href="#' + c + "-repaso\"><b>Smart repetisjon</b><span>" + (seen ? due + " Lyst til å revidere i dag" : "Start med nye spørsmål") + "</span></a>" +
      (wrong ? '<a class="pick ' + c + '" href="#' + c + "-falladas\"><b>Bare feil svar</b><span>" + wrong + " spørsmål</span></a>" : "") + "</div>";
    focusMain();
  }

  function start(mode, list, title, cert) {
    run = { mode: mode, list: list.map(function (q) { var o = shuffle([0, 1, 2, 3]); return { q: q, order: o, pick: null }; }), i: 0, t0: Date.now(), title: title, cert: cert };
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

  function question() {
    var it = run.list[run.i], q = it.q, sim = run.mode === "sim", last = run.i === run.list.length - 1;
    app.innerHTML = dashes() +
      '<p class="meta">' + esc(run.title) + " · Spørsmål " + (run.i + 1) + " av " + run.list.length + (run.title === CL.block[q.b].name ? "" : " · " + esc(CL.block[q.b].short)) + (sim ? ' · <span class="timer" id="timer">' + fmtT(Math.floor((Date.now() - run.t0) / 1000)) + "</span>" : "") + "</p>" +
      '<h1 class="qtext">' + esc(q.q) + "</h1><div class=\"opts\" role=\"group\" aria-label=\"Svar\">" +
      it.order.map(function (oi, n) {
        return '<button class="opt" data-i="' + oi + '" aria-keyshortcuts="' + (n + 1) + '"><span class="k">' + "ABCD"[n] + "</span><span>" + esc(q.o[oi]) + '</span><span class="mark"></span></button>';
      }).join("") + '</div><div id="fb" aria-live="polite"></div><div class="bar-actions"><a class="small" href="#' + run.cert + "\">Gå ut til menyen</a>" +
      (sim ? bt(last ? "Avslutt og rett" : "Neste spørsmål", "next") : "") + "</div>";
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
      if (bi === q.a) { b.classList.add("ok"); mk.textContent = "Riktig"; }
      else if (bi === i) { b.classList.add("bad"); mk.textContent = "Ditt svar"; }
      else b.classList.add("dim");
    });
    var last = run.i === run.list.length - 1;
    document.getElementById("fb").innerHTML = '<div class="expl' + (it.ok ? "" : " is-bad") + '"><p><strong>' + (it.ok ? "Riktig." : "Ikke helt.") + "</strong> " + esc(q.e) + '</p><p class="src">' + CL.srcHTML(q) + CL.errLink(q) + "</p></div>" + bt(last ? "Se resultat" : "Neste spørsmål", "next");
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
    setTitle("Resultat");
    app.innerHTML = '<p class="crumbs">' + esc(run.title) + "</p><h1>Resultat</h1><div class=\"score\"><b>" + ok + " av " + tot + "</b><span>" + pct + " % riktige" + (sim ? " · " + fmtT(secs) : "") + "</span></div>" +
      '<p>' + (wrong.length ? "Snakk ned på " + wrong.length + (wrong.length === 1 ? " Felte spørsmål" : " Falske spørsmål") + "I henhold til den norm som hver av dem kommer ut." : "Ingen feil. hver riktig løper opp spørsmålet i kassen og det vil ta mer tid å komme ut igjen.") + "</p>" +
      '<ul class="brk">' + Object.keys(by).map(function (b) { var v = by[b], p = Math.round(100 * v[0] / v[1]); return '<li style="--c:var(--' + CL.block[b].cert + ')"><span>' + esc(CL.block[b].name) + "</span><b>" + v[0] + "/" + v[1] + '</b><span class="t"><i style="width:' + p + '%"></i></span></li>'; }).join("") + "</ul>" +
      '<p class="small">' + CL.days.line() + ".</p>" +
      '<div class="btns">' + bt("Prøv andre spørsmål", "again") + '<a class="btn ghost" href="' + CL.u.progreso + "\">Se min domene disk</a><a class=\"btn ghost\" href=\"#" + run.cert + "\">En annen test</a></div>" +
      '<div class="ad" data-slot="results"></div>' +
      (wrong.length ? "<h2>Spørsmål for å gjenopprette</h2><ol class=\"review\">" + wrong.map(function (it) {
        var q = it.q;
        return "<li><h3>" + esc(q.q) + "</h3>" + (it.pick !== null ? "<p class=\"you\">Ditt svar: " + esc(q.o[it.pick]) + "</p>" : "<p class=\"you\">Uten å svare</p>") + "<p class=\"right\">Riktig: " + esc(q.o[q.a]) + "</p><p>" + esc(q.e) + '</p><p class="small">' + CL.srcHTML(q) + CL.errLink(q) + "</p></li>";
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
    if (Object.prototype.hasOwnProperty.call(D.certs, h)) return certHome(h);
    if (CL.block[h]) { var b = CL.block[h]; if (!CL.inScope(b)) return unavailable(); return start("pra", shuffle(D.questions.filter(function (q) { return q.b === h; })).slice(0, 10), b.name, b.cert); }
    if ((m = h.match(/^(\w+)-(simulacro|repaso|falladas)$/)) && D.certs[m[1]]) {
      var c = m[1], qs = inCert(c);
      if (!qs.length) return unavailable();
      if (m[2] === "simulacro") return start("sim", shuffle(qs).slice(0, 30), "Simulasjon " + certName(c), c);
      if (m[2] === "repaso") return start("pra", pickRepaso(c), "Repasjon " + certName(c), c);
      var w = shuffle(qs.filter(function (q) { return CL.store.state(q.id) === "wrong"; })).slice(0, 10);
      if (!w.length) return certHome(c);
      return start("pra", w, "faller " + certName(c), c);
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

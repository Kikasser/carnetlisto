(function () {
  "use strict";
  var CL = (window.CL = window.CL || {});
  var D = window.CL_DATA || { blocks: [], questions: [], src: {}, certs: {} };
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  CL.q = {}; D.questions.forEach(function (q) { CL.q[q.id] = q; });
  CL.block = {}; D.blocks.forEach(function (b) { CL.block[b.id] = b; });
  CL.esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  CL.srcHTML = function (q) {
    var s = D.src[q.sk] || { n: q.sk, u: "#" };
    return '<a href="' + s.u + '" rel="noopener" target="_blank">' + CL.esc(s.n) + "</a>, " + CL.esc(q.sd) + " · Vérifié " + CL.esc(D.verified);
  };

  /* ---------- perfiles locales: país y carnet (todo queda en este navegador) ---------- */
  var COUNTRY = {}; (D.countries || []).forEach(function (c) { COUNTRY[c.code] = c; });
  var has = function (o, k) { return Object.prototype.hasOwnProperty.call(o, k); };
  var PK = "cl_profiles", pdata = null, ALL = ["ES", "UE", "US"];
  CL.ls = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} },
    del: function (k) { try { localStorage.removeItem(k); } catch (e) {} }
  };
  function psave() { CL.ls.set(PK, JSON.stringify(pdata)); }
  function pload() {
    if (pdata) return pdata;
    try { pdata = JSON.parse(CL.ls.get(PK) || "null"); } catch (e) { pdata = null; }
    if (!pdata || !Array.isArray(pdata.list) || !pdata.list.length) {
      pdata = { cur: "p1", list: [{ id: "p1", name: "", country: null, cert: null }] };
      var moved = false;
      ["cl_v1", "cl_days", "cl_goal", "cl_exam"].forEach(function (k) { var v = CL.ls.get(k); if (v !== null) { CL.ls.set(k + ":p1", v); CL.ls.del(k); moved = true; } });
      if (moved) psave();
    }
    if (!pdata.list.some(function (p) { return p.id === pdata.cur; })) pdata.cur = pdata.list[0].id;
    return pdata;
  }
  function cur() { var d = pload(); return d.list.filter(function (p) { return p.id === d.cur; })[0]; }
  function K(base, id) { return base + ":" + (id || cur().id); }
  function scopesOf(code) { return has(COUNTRY, code || "") ? COUNTRY[code].scopes : ALL; }
  function certsIn(sc) {
    return Object.keys(D.certs).filter(function (c) { return D.questions.some(function (q) { return CL.block[q.b].cert === c && sc.indexOf(q.s) > -1; }); });
  }
  function inScope(q) { return scopesOf(cur().country).indexOf(q.s) > -1; }
  CL.inScope = inScope;
  CL.profile = {
    data: pload, save: psave, cur: cur, key: K,
    list: function () { return pload().list; },
    country: function (code) { code = code === undefined ? cur().country : code; return has(COUNTRY, code || "") ? COUNTRY[code] : null; },
    scopes: function (code) { return scopesOf(code === undefined ? cur().country : code); },
    certsFor: function (code) { return certsIn(scopesOf(code)); },
    certs: function () { return certsIn(scopesOf(cur().country)); },
    focus: function () { var p = cur(), cs = CL.profile.certs(), l = CL.profile.lic(p); if (l && !l.cert && !p.cert) return []; return p.cert && cs.indexOf(p.cert) > -1 ? [p.cert] : cs; },
    pool: function () { var f = CL.profile.focus(); return D.questions.filter(function (q) { return inScope(q) && f.indexOf(CL.block[q.b].cert) > -1; }); },
    info: function (c, code) {
      var base = D.certs[c], by = (base.by || {})[code === undefined ? cur().country : code];
      return { name: by && by.name || base.name, short: by && by.short || base.short, desc: by && by.desc || base.desc, ico: base.ico || "" };
    },
    set: function (country, cert, lic) { var p = cur(); p.country = country || null; p.cert = cert || null; p.lic = lic || null; psave(); },
    lic: function (p) { p = p || cur(); var c = has(COUNTRY, p.country || "") ? COUNTRY[p.country] : null; return (c && c.lics || []).filter(function (l) { return l.id === p.lic; })[0] || null; },
    use: function (id) { var d = pload(); if (d.list.some(function (p) { return p.id === id; })) { d.cur = id; psave(); } },
    add: function (name, country, cert, lic) {
      var d = pload(), n = 1;
      if (d.list.length >= 6) return null;
      d.list.forEach(function (p) { n = Math.max(n, +p.id.slice(1) + 1); });
      var p = { id: "p" + n, name: String(name || "").slice(0, 30), country: country || null, cert: cert || null, lic: lic || null };
      d.list.push(p); psave(); return p;
    },
    remove: function (id) {
      var d = pload();
      if (d.list.length < 2) return false;
      d.list = d.list.filter(function (p) { return p.id !== id; });
      ["cl_v1", "cl_days", "cl_goal", "cl_exam"].forEach(function (k) { CL.ls.del(K(k, id)); });
      if (d.cur === id) d.cur = d.list[0].id;
      psave(); return true;
    },
    label: function (p) { return p.name || "Profil " + p.id.slice(1); }
  };

  /* ---------- progreso local (por perfil) ---------- */
  var mem = null, memId = null;
  function load() {
    var id = cur().id;
    if (mem && memId === id) return mem;
    memId = id;
    try { mem = JSON.parse(CL.ls.get(K("cl_v1")) || "{}"); } catch (e) { mem = {}; }
    if (!mem || typeof mem !== "object") mem = {};
    return mem;
  }
  function save() { CL.ls.set(K("cl_v1"), JSON.stringify(mem)); }
  CL.store = {
    all: load,
    rec: function (id, ok) {
      var m = load(), r = m[id] || { b: 0, n: 0, c: 0, t: 0, l: 0 };
      r.n++; r.t = Date.now();
      if (ok) { r.c++; r.b = Math.min(4, r.b + 1); r.l = 1; } else { r.b = 0; r.l = 0; }
      m[id] = r; save(); if (CL.days) CL.days.add();
    },
    reset: function () { mem = {}; CL.ls.del(K("cl_v1")); CL.ls.del(K("cl_days")); },
    state: function (id) {
      var r = load()[id];
      if (!r) return "new";
      if (!r.l) return "wrong";
      return r.b >= 3 ? "mastered" : "learning";
    },
    due: function (id) {
      var r = load()[id];
      if (!r) return true;
      return Date.now() - r.t >= [0, 1, 3, 7, 14][r.b] * 864e5;
    }
  };

  /* ---------- objetivo diario y racha ---------- */
  var DAY = 864e5;
  function dkey(t) { var d = new Date(t); return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); }
  function ldays() { try { return JSON.parse(CL.ls.get(K("cl_days")) || "{}") || {}; } catch (e) { return {}; } }
  function noon() { var b = new Date(); b.setHours(12, 0, 0, 0); return b.getTime(); }
  CL.days = {
    count: function () { return ldays()[dkey(noon())] || 0; },
    add: function () { var m = ldays(), k = dkey(noon()); m[k] = (m[k] || 0) + 1; CL.ls.set(K("cl_days"), JSON.stringify(m)); },
    streak: function () {
      var m = ldays(), n = 0, t = noon(), i = m[dkey(t)] ? 0 : 1;
      for (; m[dkey(t - i * DAY)]; i++) n++;
      return n;
    },
    goal: function () { return +CL.ls.get(K("cl_goal")) || 10; },
    setGoal: function (v) { CL.ls.set(K("cl_goal"), String(v)); },
    exam: function () { return CL.ls.get(K("cl_exam")) || ""; },
    setExam: function (v) { CL.ls.set(K("cl_exam"), v); },
    line: function () {
      var n = CL.days.count(), g = CL.days.goal(), st = CL.days.streak();
      return "Aujourd’hui vous portez " + n + " de " + g + " questions" + (st ? " · série de " + st + (st === 1 ? " Journée" : " jours") : "");
    }
  };
  CL.errLink = function (q) { return ' · <a href="' + CL.u.contacto + "#error=" + q.id + "\">Signaler une erreur</a>"; };

  /* ---------- disco de dominio ---------- */
  CL.dial = function (el, certs, lit, intro) {
    if (!el) return;
    var blocks = D.blocks.filter(function (b) { return certs.indexOf(b.cert) > -1 && inScope(b); });
    var qs = D.questions.filter(function (q) { return blocks.some(function (b) { return b.id === q.b; }); });
    var S = 440, c = S / 2, r1 = 112, r2 = 178, gap = 7;
    var per = (360 - gap * blocks.length) / Math.max(qs.length, 1);
    var ang = -90 + gap / 2, out = "", mast = 0, arcs = "", idx = 0;
    var rad = function (a) { return a * Math.PI / 180; };
    var P = function (r, a) { return (c + r * Math.cos(rad(a))).toFixed(2) + " " + (c + r * Math.sin(rad(a))).toFixed(2); };
    var w = Math.max(1.3, Math.min(5, per * rad(1) * r2 * 0.55));
    blocks.forEach(function (b) {
      var bq = qs.filter(function (q) { return q.b === b.id; });
      var start = ang;
      bq.forEach(function (q) {
        var a = ang + per / 2, st = CL.store.state(q.id);
        if (st === "mastered") mast++;
        var ratio = { "new": 0.42, learning: 0.7, mastered: 1, wrong: 1 }[st];
        var rin = r2 - (r2 - r1) * ratio;
        out += '<line class="tk s-' + st + (lit === q.id ? " lit" : "") + '" data-id="' + q.id + '" style="--c:var(--' + b.cert + ');--i:' + (idx++) + ';--L:' + (r2 - rin).toFixed(1) + ';stroke-width:' + w.toFixed(2) + '" x1="' + P(r2, a).split(" ").join('" y1="') + '" x2="' + P(rin, a).split(" ").join('" y2="') + '"/>';
        if (st === "wrong") out += '<circle class="dot-wrong" cx="' + P(r1 - 8, a).split(" ")[0] + '" cy="' + P(r1 - 8, a).split(" ")[1] + '" r="2.6"/>';
        ang += per;
      });
      var end = ang, ra = r2 + 12, la = end - start > 180 ? 1 : 0;
      arcs += '<path class="arc" style="--c:var(--' + b.cert + ')" d="M' + P(ra, start + 0.6) + " A" + ra + " " + ra + " 0 " + la + " 1 " + P(ra, end - 0.6) + '"/>';
      ang += gap;
    });
    var pct = qs.length ? Math.round(100 * mast / qs.length) : 0;
    var label = certs.length === 1 ? CL.profile.info(certs[0]).name : "Tableau de progression";
    el.innerHTML = '<svg class="dial' + (lit ? " pulse" : "") + (intro ? " intro" : "") + '" viewBox="0 0 ' + S + " " + S + "\" role=\"img\" aria-label=\"Tableau de progression : " + mast + " de " + qs.length + " questions maîtrisées\">" +
      '<circle class="face" cx="' + c + '" cy="' + c + '" r="' + (r2 + 24) + '"/><circle class="rim" cx="' + c + '" cy="' + c + '" r="' + (r2 + 24) + '"/>' +
      arcs + out +
      '<text class="big" x="' + c + '" y="' + (c + 12) + '">' + pct + ' %</text><text class="sub" x="' + c + '" y="' + (c + 38) + "\">maîtrisé</text>" +
      '<text class="sub" x="' + c + '" y="' + (c - 40) + '">' + CL.esc(label) + "</text></svg>";
  };
  CL.legend = function (el, certs) {
    if (!el) return;
    el.innerHTML = D.blocks.filter(function (b) { return certs.indexOf(b.cert) > -1 && inScope(b); }).map(function (b) {
      var qs = D.questions.filter(function (q) { return q.b === b.id; });
      var m = qs.filter(function (q) { return CL.store.state(q.id) === "mastered"; }).length;
      return '<li style="--c:var(--' + b.cert + ')"><span class="sw"></span>' + CL.esc(b.short) + " · " + m + "/" + qs.length + "</li>";
    }).join("");
  };
  CL.rows = function () {
    $$("[data-block]").forEach(function (a) {
      var qs = D.questions.filter(function (q) { return q.b === a.dataset.block; });
      var m = qs.filter(function (q) { return CL.store.state(q.id) === "mastered"; }).length;
      var bar = $(".bar", a), n = $(".n", a);
      if (bar) bar.innerHTML = qs.map(function (q) { return "<i" + (CL.store.state(q.id) === "mastered" ? ' class="on"' : "") + "></i>"; }).join("");
      if (n) n.textContent = qs.length + " questions" + (m ? " · " + m + " maîtrisées" : "");
    });
  };

  /* ---------- anuncios (solo si la configuración está completa) ---------- */
  var adsLoaded = false;
  CL.ads = {
    scan: function (root) {
      $$(".ad:not([data-ad])", root).forEach(function (el) {
        el.dataset.ad = "1";
        var cfg = window.CL_ADS || {}, slot = (cfg.slots || {})[el.dataset.slot];
        var ok = cfg.enabled && /^ca-pub-\d{10,}$/.test(cfg.client || "") && /^\d+$/.test(slot || "");
        if (!ok) {
          if (cfg.preview) { el.classList.add("ph"); el.textContent = "Publicité · espace réservé (viste préalable, ne apparaît pas sur le site publié)"; }
          else el.remove();
          return;
        }
        if (!adsLoaded) {
          adsLoaded = true;
          var s = document.createElement("script");
          s.async = true; s.crossOrigin = "anonymous";
          s.src = "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=" + cfg.client;
          document.head.appendChild(s);
        }
        el.classList.add("on");
        var ins = document.createElement("ins");
        ins.className = "adsbygoogle"; ins.style.display = "block";
        ins.setAttribute("data-ad-client", cfg.client); ins.setAttribute("data-ad-slot", slot);
        ins.setAttribute("data-ad-format", "auto"); ins.setAttribute("data-full-width-responsive", "true");
        el.appendChild(ins);
        try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) {}
      });
    }
  };

  /* ---------- tema y menú ---------- */
  var root = document.documentElement;
  var tb = $("#theme-btn");
  if (tb) tb.addEventListener("click", function () {
    var dark = root.dataset.theme ? root.dataset.theme === "dark" : matchMedia("(prefers-color-scheme:dark)").matches;
    var t = dark ? "light" : "dark";
    root.dataset.theme = t;
    try { localStorage.setItem("cl_theme", t); } catch (e) {}
    tb.setAttribute("aria-pressed", String(t === "dark"));
  });
  var mb = $("#menu-btn"), nav = $("#nav");
  if (mb && nav) mb.addEventListener("click", function () {
    var o = nav.classList.toggle("open");
    mb.setAttribute("aria-expanded", String(o));
  });
  var ap = $("#ad-prefs");
  if (ap && (window.CL_ADS || {}).enabled) {
    ap.hidden = false;
    ap.addEventListener("click", function () {
      try { window.googlefc = window.googlefc || {}; googlefc.callbackQueue = googlefc.callbackQueue || []; googlefc.callbackQueue.push(googlefc.showRevocationMessage); } catch (e) {}
    });
  }

  /* ---------- pregunta de muestra (portada) ---------- */
  function demo() {
    var box = $("#demo-q");
    if (!box) return;
    var q = CL.q[box.dataset.q], f = CL.profile.focus();
    if (!q || !inScope(q) || f.indexOf(CL.block[q.b].cert) < 0) q = CL.profile.pool()[0];
    if (!q) { var sec = box.closest("section"); if (sec) sec.hidden = true; return; }
    var order = [0, 1, 2, 3].sort(function () { return Math.random() - 0.5; });
    box.innerHTML = '<p class="meta">' + CL.esc(CL.block[q.b].name) + '</p><h3 class="qtext" style="font-size:1.5rem">' + CL.esc(q.q) + '</h3><div class="opts">' +
      order.map(function (i, n) {
        return '<button class="opt" data-i="' + i + '"><span class="k">' + "ABCD"[n] + "</span><span>" + CL.esc(q.o[i]) + '</span><span class="mark"></span></button>';
      }).join("") + '</div><div id="demo-ex" aria-live="polite"></div>';
    $$(".opt", box).forEach(function (b) {
      b.addEventListener("click", function () {
        var i = +b.dataset.i, ok = i === q.a;
        CL.store.rec(q.id, ok);
        $$(".opt", box).forEach(function (o) {
          o.disabled = true;
          if (+o.dataset.i === q.a) { o.classList.add("ok"); $(".mark", o).textContent = "Correct"; }
          else if (o === b) { o.classList.add("bad"); $(".mark", o).textContent = "Votre réponse"; }
          else o.classList.add("dim");
        });
        $("#demo-ex").innerHTML = '<div class="expl' + (ok ? "" : " is-bad") + '"><p><strong>' + (ok ? "Correct." : "Pas tout à fait.") + "</strong> " + CL.esc(q.e) + '</p><p class="src">' + CL.srcHTML(q) + CL.errLink(q) + "</p></div>" +
          "<p class=\"small\">Votre réponse marque déjà une souris sur le disque ci-dessus. Il est stocké uniquement dans ce navigateur.</p>";
        CL.dial($("#dial-hero"), f, q.id);
        CL.legend($("#legend-hero"), f);
        CL.rows();
      });
    });
  }

  /* ---------- progreso ---------- */
  function progress() {
    var r = $("#progress-root");
    if (!r) return;
    var html = "", certs = CL.profile.certs();
    if (!certs.length) { r.innerHTML = "<div class=\"note\">Votre profil n’a pas encore de tests. <a href=\"" + CL.u.perfil + "\">Changer de pays ou de permis</a></div>"; return; }
    certs.forEach(function (c) {
      var qs = D.questions.filter(function (q) { return CL.block[q.b].cert === c && inScope(q); });
      var seen = qs.filter(function (q) { return CL.store.all()[q.id]; });
      var n = 0, k = 0; seen.forEach(function (q) { var x = CL.store.all()[q.id]; n += x.n; k += x.c; });
      var m = qs.filter(function (q) { return CL.store.state(q.id) === "mastered"; }).length;
      var due = seen.filter(function (q) { return CL.store.due(q.id); }).length;
      html += '<section class="cert ' + c + '"><div><h2>' + CL.esc(CL.profile.info(c).name) + '</h2><div id="d-' + c + '"></div><ul class="legend" id="l-' + c + '"></ul></div><div>' +
        "<table class=\"tbl\"><tbody><tr><td>Questions vues</td><td><b>" + seen.length + " de " + qs.length + "</b></td></tr>" +
        "<tr><td>dominée</td><td><b>" + m + "</b></td></tr>" +
        "<tr><td>Bonnes réponses</td><td><b>" + (n ? Math.round(100 * k / n) + " %" : "—") + "</b> (" + k + " de " + n + ")</td></tr>" +
        "<tr><td>Toca repenser aujourd'hui</td><td><b>" + due + "</b></td></tr></tbody></table>" +
        '<div class="btns"><a class="btn" href="' + CL.u.test + "#" + c + "-repaso\">Repasser le pendant</a><a class=\"btn ghost\" href=\"" + CL.u.test + "#" + c + "\">Choisir un test</a></div></div></section>";
    });
    r.innerHTML = html;
    certs.forEach(function (c) { CL.dial($("#d-" + c), [c]); CL.legend($("#l-" + c), [c]); });
    var rs = $("#reset-btn");
    if (rs) rs.addEventListener("click", function () {
      if (confirm("« Le progrès du profil »" + CL.profile.label(CL.profile.cur()) + "» sur ce navigateur? ne peut pas être déconnecté.")) { CL.store.reset(); goalBox(); progress(); }
    });
  }

  /* ---------- calculadora de pausas ---------- */
  function pausas() {
    var f = $("#pausas");
    if (!f) return;
    var fmt = function (m) { return Math.floor(m / 60) + " h " + ("0" + (m % 60)).slice(-2) + " min"; };
    function calc() {
      var v = function (id) { return Math.max(0, +($("#" + id).value) || 0); };
      var s1 = v("h1") * 60 + v("m1"), s2 = v("h2") * 60 + v("m2"), ext = +$("#ext").value;
      var allowed = ext < 2 ? 600 : 540;
      var remBreak = 270 - s1, remDay = allowed - s2, out = [];
      if (remBreak <= 0) out.push(["warn", "Toca pause déjà", "Vous êtes arrivé à 4 h 30 min de conduite sans pause complète: 45 minutes consécutives, ou 15 et après 30 minutes."]);
      else out.push(["", "pause en " + fmt(remBreak), "C'est le temps qui vous reste avant la pause de 45 minutes (ou de sa première partie de 15)."]);
      if (s2 < 540) out.push(["", "Il reste " + fmt(540 - s2) + " Jusqu’à 9 heures par jour", ext < 2 ? "Cette semaine, vous pouvez encore augmenter à 10 heures. " + (2 - ext) + (2 - ext === 1 ? " une fois." : " parfois .") : "Vous avez déjà utilisé les deux extensions à 10 heures cette semaine."]);
      else if (remDay > 0) out.push(["warn", "Plus de 9 heures : uniquement pour une extension", "Tu te reste " + fmt(remDay) + " à 10h, il s’agirait d’une extension " + (ext + 1) + " de 2 de cette semaine."]);
      else out.push(["warn", "Limite quotidien atteint", "Vous ne pouvez pas continuer à conduire aujourd'hui selon ces données."]);
      var can = Math.max(0, Math.min(remBreak, remDay));
      out.unshift([can > 0 ? "" : "warn", can > 0 ? "Vous pouvez conduire " + fmt(can) + " plus" : "Vous ne pouvez pas continuer à conduire", "Avant d'avoir à arrêter par la pause ou par le délai quotidien, ce qui arrive plus tôt."]);
      $("#pausas-out").innerHTML = out.map(function (o) { return '<div class="res ' + o[0] + '"><b>' + CL.esc(o[1]) + "</b>" + CL.esc(o[2]) + "</div>"; }).join("");
    }
    f.addEventListener("input", calc);
    f.addEventListener("submit", function (e) { e.preventDefault(); calc(); });
    calc();
  }

  /* ---------- objetivo, racha y plan de estudio ---------- */
  function goalBox() {
    var g = $("#goal-root");
    if (!g) return;
    var n = CL.days.count(), goal = CL.days.goal(), st = CL.days.streak(), exam = CL.days.exam();
    var shown = Math.min(goal, 30), fill = Math.min(shown, Math.round(shown * n / goal)), dash = "";
    for (var i = 0; i < shown; i++) dash += "<i" + (i < fill ? ' class="ok"' : "") + "></i>";
    var plan = "";
    if (exam) {
      var days = Math.ceil((new Date(exam + "T12:00:00") - new Date()) / DAY);
      var left = CL.profile.pool().filter(function (q) { return CL.store.state(q.id) !== "mastered"; }).length;
      if (days > 0 && left) plan = "Tu te reste " + left + " Les questions de domination et " + days + (days === 1 ? " Journée" : " jours") + ": une " + Math.ceil(left / days) + " au jour de la moyenne.";
      else if (days > 0) plan = "Vous maîtrisez déjà toutes les questions. Repasez de temps en temps pour ne pas les oublier.";
      else plan = "La date d’examen que vous avez indiquée est déjà passée.";
    }
    g.innerHTML = "<section class=\"goalbox\"><h2>Aujourd’hui</h2><p class=\"score\" style=\"margin:0\"><b>" + n + " de " + goal + "</b><span>" + (n >= goal ? "Objectif accompli" : "Questions répondues") + "</span></p>" +
      '<p>' + (st ? "Racha de <strong>" + st + (st === 1 ? " Journée</strong> Suivant" : " jours</strong> Suivant") + " en pratiquant ." : "Rappelez-vous une question aujourd’hui et commencez votre randonnée.") + '</p><div class="dashes" aria-hidden="true">' + dash + "</div>" +
      "<div class=\"fields\"><div><label for=\"goal-sel\">Objectif quotidien</label><select id=\"goal-sel\">" + [5, 10, 20, 30].map(function (v) { return '<option value="' + v + '"' + (v === goal ? " selected" : "") + ">" + v + " questions</option>"; }).join("") + "</select></div>" +
      "<div><label for=\"exam-in\">Date de votre examen</label><input type=\"date\" id=\"exam-in\" value=\"" + CL.esc(exam) + '"></div></div><p id="plan-out">' + plan + "</p></section>";
    $("#goal-sel").addEventListener("change", function (e) { CL.days.setGoal(+e.target.value); goalBox(); });
    $("#exam-in").addEventListener("change", function (e) { CL.days.setExam(e.target.value); goalBox(); });
  }

  /* ---------- calculadora de circuitos de la vivienda ---------- */
  function circ() {
    var f = $("#circ-tool");
    if (!f) return;
    function calc() {
      var v = function (id) { return Math.max(0, +$("#" + id).value || 0); }, c = function (id) { return $("#" + id).checked; };
      var sup = v("c-sup"), luz = Math.max(1, v("c-luz")), tom = Math.max(1, v("c-tom"));
      var cal = c("c-cal"), aire = c("c-aire"), sec = c("c-sec"), aut = c("c-aut"), ve = c("c-ve");
      var rows = [["C1", "éclairage", 1, "1,5 mm²", "10 A"], ["C2", "Tomes d'utilisation générale", 1, "2,5 mm²", "16 A"], ["C3", "Cuisine et four", 1, "6 mm²", "25 A"],
        ["C4", "Lavante, lave-vaisselle et thermo", 1, "4 mm²", "20 A"], ["C5", "Bain et salle de cuisine", 1, "2,5 mm²", "16 A"]];
      var x1 = Math.ceil(luz / 30) - 1, x2 = Math.ceil(tom / 20) - 1;
      if (sup > 160 && x2 < 1) x2 = 1;
      if (x1 > 0) rows.push(["C6", "Lumière supplémentaire (type C1)", x1, "1,5 mm²", "10 A"]);
      if (x2 > 0) rows.push(["C7", "Toumes supplémentaires (type C2)", x2, "2,5 mm²", "16 A"]);
      if (cal) rows.push(["C8", "chauffage", 1, "6 mm²", "25 A"]);
      if (aire) rows.push(["C9", "air conditionné", 1, "6 mm²", "25 A"]);
      if (sec) rows.push(["C10", "séchage", 1, "2,5 mm²", "16 A"]);
      if (aut) rows.push(["C11", "Automatisation", 1, "1,5 mm²", "10 A"]);
      if (ve) rows.push(["C13", "Recarge de véhicule électrique", 1, "2,5 mm²", "Selon ITC-BT-52"]);
      var elev = sup > 160 || cal || aire || sec || aut || ve || x1 > 0 || x2 > 0;
      var total = rows.reduce(function (a, r) { return a + r[2]; }, 0), dif = Math.ceil(total / 5);
      $("#circ-out").innerHTML = "<div class=\"res\"><b>électrification " + (elev ? "elevada" : "Les bases") + "</b>prévision de puissance non inférieure à " + (elev ? "9.200" : "5.750") + " W. " + total + " des circuits et, au moins, " + dif + (dif === 1 ? " Interrupteur différentiel" : " Interrupteurs différentiels") + " à 30 mA.</div>" +
        "<div class=\"tbl-wrap\"><table class=\"tbl keep\"><thead><tr><th>Circuit</th><th>Le destin</th><th>quantité</th><th>Section minimale</th><th>automatique</th></tr></thead><tbody>" +
        rows.map(function (r) { return "<tr><td><strong>" + r[0] + "</strong></td><td>" + r[1] + "</td><td>" + r[2] + "</td><td>" + r[3] + "</td><td>" + r[4] + "</td></tr>"; }).join("") + "</tbody></table></div>";
    }
    f.addEventListener("input", calc); f.addEventListener("change", calc);
    f.addEventListener("submit", function (e) { e.preventDefault(); calc(); });
    calc();
  }

  /* ---------- sección del conductor de protección ---------- */
  function pe() {
    var f = $("#pe-tool");
    if (!f) return;
    var fmt = function (n) { return String(n).replace(".", ","); };
    function calc() {
      var S = +$("#pe-s").value, p = S <= 16 ? S : S <= 35 ? 16 : S / 2;
      var why = S <= 16 ? "Avec des phases de 16 mm² Tout comme la phase." : S <= 35 ? "Les phases entre 16 et 35 mm², 16 mm²." : "Avec plus de phases de 35 mm² La moitié de la phase.";
      $("#pe-out").innerHTML = "<div class=\"res\"><b>Conducteur de protection : " + fmt(p) + " mm²</b>" + why + "</div>";
    }
    f.addEventListener("input", calc); f.addEventListener("change", calc);
    calc();
  }

  /* ---------- aviso de error: referencia de la pregunta ---------- */
  function contactoErr() {
    var b = $("#err-box");
    if (!b) return;
    var m = location.hash.match(/^#error=([\w-]+)/);
    if (!m || !CL.q[m[1]]) return;
    var q = CL.q[m[1]];
    b.hidden = false;
    b.innerHTML = "<strong>Vous allez signaler une erreur dans cette question</strong><p style=\"margin:8px 0 0\">" + CL.esc(q.q) + "</p><p class=\"small\" style=\"margin:6px 0 0\">Référence : " + q.id + ". Copia la referencia en tu mensaje e indica qué norma contradice la respuesta.</p>";
  }

  /* ---------- contacto: petición de un carnet nuevo ---------- */
  function contactoReq() {
    var b = $("#req-box");
    if (!b) return;
    var m = location.hash.match(/^#pedir(?:=(\w+)(?:-(\w+))?)?/);
    if (!m) return;
    var c = m[1] && has(COUNTRY, m[1]) ? COUNTRY[m[1]] : null;
    var l = c && m[2] ? (c.lics || []).filter(function (x) { return x.id === m[2]; })[0] : null;
    b.hidden = false;
    b.innerHTML = "<strong>Vous allez demander un nouveau carnet" + (c ? " Pour " + CL.esc(c.name) : "") + (l ? " (" + CL.esc(l.name) + ")" : "") + "</strong><p style=\"margin:8px 0 0\">Dis-nous quel carnet vous avez besoin, quel organisme l'examine et, si vous pouvez, le lien à la norme ou au thème officiel.</p>";
  }

  /* ---------- contenido según el perfil: ámbito de cada página y sección ---------- */
  function scopeUI() {
    var p = cur(), c = CL.profile.country(), sc = CL.profile.scopes(), certs = CL.profile.certs();
    $$("[data-scope]").forEach(function (el) { if (el.tagName !== "MAIN" && sc.indexOf(el.dataset.scope) < 0) el.hidden = true; });
    $$("[data-only]").forEach(function (el) { el.hidden = el.dataset.only !== p.country; });
    $$("[data-not]").forEach(function (el) { if (el.dataset.not === p.country) el.hidden = true; });
    $$("[data-cert]").forEach(function (el) { if (certs.indexOf(el.dataset.cert) < 0) el.hidden = true; });
    $$("[data-anycert]").forEach(function (el) { if (!certs.length) el.hidden = true; });
    $$("[data-sim]").forEach(function (el) {
      var n = Math.min(30, D.questions.filter(function (q) { return CL.block[q.b].cert === el.dataset.sim && inScope(q); }).length);
      if (n) el.textContent = "Simulateur de " + n + " questions";
    });
    $$("ul.rows").forEach(function (ul) {
      if ($$("li", ul).some(function (li) { return !li.hidden; })) return;
      ul.hidden = true;
      var h = ul.previousElementSibling;
      if (h && h.tagName === "H2") h.hidden = true;
    });
    $$("section").forEach(function (sec) {
      var uls = $$("ul.rows", sec);
      if (uls.length && uls.every(function (u) { return u.hidden; })) sec.hidden = true;
    });
    var m = $("main[data-scope]");
    var ms = m ? m.dataset.scope.split(",") : [], names = { ES: "Espagne", UE: "L’UE", US: "EE. UU." };
    if (m && c && !ms.some(function (x) { return sc.indexOf(x) > -1; })) {
      var w = document.createElement("div");
      w.className = "wrap";
      w.innerHTML = "<div class=\"note warn\"><strong>Cette page traite des règles de " + ms.map(function (x) { return names[x] || "Un autre pays"; }).join(" et ") + ".</strong> Votre profil est «" + CL.esc(c.name) + "« Et peut-être qu’il ne vous applique pas. <a href=\"" + CL.u.paises + "\">Pays couverts</a></div>";
      m.insertBefore(w, m.firstChild);
    }
    var nv = $("#nav");
    if (nv) {
      var a = document.createElement("a");
      a.className = "profchip"; a.href = CL.u.perfil;
      var pl = CL.profile.lic();
      a.textContent = c ? c.badge + (p.cert && certs.indexOf(p.cert) > -1 ? " · " + CL.profile.info(p.cert).short : pl ? " · " + pl.name : "") : "Choisir un pays";
      a.title = "Votre pays et votre carte : " + CL.profile.label(p);
      nv.appendChild(a);
    }
  }

  /* ---------- arranque ---------- */
  scopeUI();
  var focus = CL.profile.focus();
  CL.dial($("#dial-hero"), focus, null, true);
  CL.legend($("#legend-hero"), focus);
  if (!focus.length && $(".hero-dial")) $(".hero-dial").hidden = true;
  var chip = $("#streak-chip");
  if (chip && CL.days.count() + CL.days.streak() > 0) { chip.hidden = false; chip.textContent = CL.days.line(); }
  $$("[data-dial]").forEach(function (el) { CL.dial(el, el.dataset.dial.split(",")); });
  $$("[data-legend]").forEach(function (el) { CL.legend(el, el.dataset.legend.split(",")); });
  CL.rows(); demo(); progress(); goalBox(); pausas(); circ(); pe(); contactoErr(); contactoReq();
  CL.ads.scan(document);
  if (CL.sw && "serviceWorker" in navigator) { try { navigator.serviceWorker.register(CL.u.sw); } catch (e) {} }
})();

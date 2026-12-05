(function () {
  "use strict";
  var CL = window.CL, D = window.CL_DATA;
  if (!CL || !CL.profile) return;
  var P = CL.profile, esc = CL.esc;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var hasCert = function (k) { return typeof k === "string" && Object.prototype.hasOwnProperty.call(D.certs, k); };
  var licValid = function (code, id) {
    var c = P.country(code);
    return c && typeof id === "string" && (c.lics || []).some(function (l) { return l.id === id; }) ? id : null;
  };
  var licOf2 = function (code, id) { var c = P.country(code); return c && c.lics ? (c.lics.filter(function (l) { return l.id === id; })[0] || null) : null; };
  var count = function (cert, code) {
    var sc = P.scopes(code);
    return D.questions.filter(function (q) { return CL.block[q.b].cert === cert && sc.indexOf(q.s) > -1; }).length;
  };

  /* ================= portada: elegir país y carnet ================= */
  function startPanel() {
    var root = $("#start-root");
    if (!root) return;
    var hb = $("#hero-btns");
    if (hb) hb.hidden = true;
    var st = { country: P.cur().country, lic: P.cur().lic, edit: false };
    var licOf = function (code, id) { var c = P.country(code); return c && c.lics ? (c.lics.filter(function (l) { return l.id === id; })[0] || null) : null; };

    function chips() {
      return "<fieldset class=\"cfield\"><legend>Van welk land studeren jullie?</legend><div class=\"cchips\">" + D.countries.map(function (c) {
        return '<label class="cchip' + (c.live ? "" : " soon") + '"><input type="radio" name="pais" value="' + c.code + '"' + (c.code === st.country ? " checked" : "") + '><span class="cc">' + esc(c.badge) + '</span><span class="cn">' + esc(c.name) + "</span></label>";
      }).join("") + "</div><p class=\"small\" style=\"margin:10px 0 0\">Borde discontinuo: er zijn nog geen tests voor dat land.</p></fieldset>";
    }
    function certStep() {
      var c = P.country(st.country);
      if (!c) return "<p class=\"small\" style=\"margin:0\">Kies uw land en we tonen u de carnets die u kunt oefenen.</p>";
      if (!c.live) {
        return "<div class=\"note\" style=\"margin:0 0 14px\"><strong>We hebben nog geen toetsen voor " + esc(c.name) + ".</strong> We voegen slechts een land toe wanneer we elke vraag kunnen contrasteren met zijn officiële norm, en die norm is niet het Spaanse.</div>" +
          '<div class="btns" style="margin-top:0"><a class="btn" href="' + CL.u.contacto + "#pedir=" + c.code + "\">Mijn carnet vragen</a><button type=\"button\" class=\"btn ghost\" data-act=\"demo\">Kijk hoe het werkt met Spanje</button></div>" +
          '<p class="small" style="margin:12px 0 0"><a href="' + CL.u.paises + "\">Landenoverzicht</a></p>";
      }
      var lics = c.lics || [], cur = licOf(c.code, st.lic);
      var licHtml = lics.length ? "<fieldset class=\"cfield\"><legend>Welke rijbewijs wil je?</legend><div class=\"lics\">" + lics.map(function (l) {
        return '<button type="button" class="lic' + (cur && cur.id === l.id ? " on" : "") + '" data-lic="' + l.id + '" aria-pressed="' + (cur && cur.id === l.id) + '">' + esc(l.name) + "</button>";
      }).join("") + '</div><div id="lic-info" class="licinfo" aria-live="polite">' + licInfo(c, cur) + "</div></fieldset>" : "";
      return licHtml + '<fieldset class="cfield"><legend>' + (lics.length ? "Of kies een professionele kaart" : "Welke kaart wil je halen?") + '</legend><div class="picker" style="margin:0">' + P.certsFor(c.code).map(function (k) {
        var i = P.info(k, c.code);
        return '<button type="button" class="pick ' + k + '" data-cert="' + k + '"><i class="ico" aria-hidden="true"><svg viewBox="0 0 48 48" focusable="false">' + i.ico + "</svg></i><b>" + esc(i.name) + "</b><span>" + esc(i.desc) + " " + count(k, c.code) + " Vragen van.</span></button>";
      }).join("") + "</div></fieldset>";
    }
    function licInfo(c, l) {
      if (!l) return "<p class=\"small\" style=\"margin:10px 0 0\">Kies een vergunning om te zien welke tests je hebt.</p>";
      var h = '<p style="margin:10px 0 8px"><b>' + esc(l.name) + ":</b> " + esc(l.desc) + ".</p>";
      if (l.cert && P.certsFor(c.code).indexOf(l.cert) > -1) {
        return h + "<p class=\"small\" style=\"margin:0 0 10px\">Wat er is: de test »" + esc(P.info(l.cert, c.code).name) + "“Het is geen kwestie van het examen van de vergunning.</p><button type=\"button\" class=\"btn\" data-save=\"1\">Deze test beoefenen</button>";
      }
      return h + "<p class=\"small\" style=\"margin:0 0 10px\">Er zijn nog geen tests voor deze toestemming. we bewaren het op uw profiel en u kunt het bestellen.</p><div class=\"btns\" style=\"margin-top:0\"><button type=\"button\" class=\"btn\" data-save=\"1\">Bewaar deze vergunning</button><a class=\"btn ghost\" href=\"" + CL.u.contacto + "#pedir=" + c.code + "-" + l.id + "\">Vraag deze toets aan</a></div>";
    }
    function summary(p, c) {
      var i = P.info(p.cert), seen = P.pool().filter(function (q) { return CL.store.all()[q.id]; }).length;
      root.innerHTML = '<div class="start"><p class="who"><span class="cc">' + esc(c.badge) + '</span><span><b>' + esc(i.name) + '</b><br><span class="small">' + esc(c.name) + (P.lic(p) ? " · toestemming " + esc(P.lic(p).name) : "") + (P.list().length > 1 ? " · " + esc(P.label(p)) : "") + "</span></span></p>" +
        '<div class="btns"><a class="btn" href="' + CL.u.test + "#" + p.cert + '-repaso">' + (seen ? "Volg de review" : "Begin met oefenen") + '</a><a class="btn ghost" href="' + CL.u[p.cert] + "\">Zie het " + esc(i.short) + "</a></div>" +
        "<p class=\"small\" style=\"margin:14px 0 0\"><button type=\"button\" class=\"linkbtn\" id=\"chg\">Wijzig land of rijbewijs</button> · <a href=\"" + CL.u.perfil + "\">Mijn profielen</a></p></div>";
      $("#chg").addEventListener("click", function () { st.edit = true; render(); $("#start-root input:checked, #start-root input").focus(); });
    }
    function wireCerts() {
      $$("[data-cert]", root).forEach(function (b) {
        b.addEventListener("click", function () {
          var l = licOf(st.country, st.lic);
          P.set(st.country, b.dataset.cert, l && l.cert === b.dataset.cert ? l.id : null); location.reload();
        });
      });
      $$("[data-lic]", root).forEach(function (b) {
        b.addEventListener("click", function () {
          st.lic = b.dataset.lic;
          $$("[data-lic]", root).forEach(function (x) { var on = x === b; x.classList.toggle("on", on); x.setAttribute("aria-pressed", on); });
          var c = P.country(st.country), box = $("#lic-info", root);
          box.innerHTML = licInfo(c, licOf(st.country, st.lic)); wireSave();
        });
      });
      wireSave();
      var d = $("[data-act=demo]", root);
      if (d) d.addEventListener("click", function () { P.set("ES", null); location.reload(); });
    }
    function wireSave() {
      var s = $("[data-save]", root);
      if (s) s.addEventListener("click", function () { var l = licOf(st.country, st.lic); if (l) { P.set(st.country, l.cert, l.id); location.reload(); } });
    }
    function waiting(p, c, l) {
      root.innerHTML = '<div class="start"><p class="who"><span class="cc">' + esc(c.badge) + "</span><span><b>Toelating " + esc(l.name) + '</b><br><span class="small">' + esc(c.name) + (P.list().length > 1 ? " · " + esc(P.label(p)) : "") + "</span></span></p>" +
        "<div class=\"note\" style=\"margin:0 0 14px\"><strong>Er zijn nog geen vergunningstests " + esc(l.name) + ".</strong> Als er ze zijn, zult u ze hier zien.Tussentijds kunt u het vragen, zodat we weten dat het nodig is.</div>" +
        '<div class="btns" style="margin-top:0"><a class="btn" href="' + CL.u.contacto + "#pedir=" + c.code + "-" + l.id + "\">Vraag deze toets aan</a><button type=\"button\" class=\"btn ghost\" id=\"chg\">Land of toestemming wijzigen</button></div>" +
        '<p class="small" style="margin:14px 0 0"><a href="' + CL.u.paises + "\">Landenoverzicht</a> · <a href=\"" + CL.u.perfil + "\">Mijn profielen</a></p></div>";
      $("#chg").addEventListener("click", function () { st.edit = true; render(); });
    }
    function render() {
      var p = P.cur(), c = P.country(), ok = c && c.live && p.cert && P.certs().indexOf(p.cert) > -1;
      if (ok && !st.edit) return summary(p, c);
      var pl = P.lic(p);
      if (!ok && c && c.live && pl && !pl.cert && !st.edit) return waiting(p, c, pl);
      root.innerHTML = '<div class="start">' + chips() + '<div id="cert-step">' + certStep() + "</div>" +
        (ok ? "<p class=\"small\" style=\"margin:12px 0 0\"><button type=\"button\" class=\"linkbtn\" id=\"cancel\">annuleren</button></p>" : "") + "</div>";
      $$("input[name=pais]", root).forEach(function (r) {
        r.addEventListener("change", function () { st.country = r.value; $("#cert-step").innerHTML = certStep(); wireCerts(); });
      });
      var cn = $("#cancel");
      if (cn) cn.addEventListener("click", function () { st.edit = false; st.country = P.cur().country; render(); });
      wireCerts();
    }
    render();
  }

  /* ================= página de perfiles ================= */
  var ISO = /^\d{4}-\d{2}-\d{2}$/;
  function stat(p) {
    var c = P.country(p.country);
    if (c && !c.live) return "Er zijn nog geen tests voor " + c.name + ".";
    var sc = P.scopes(p.country), certs = p.cert ? [p.cert] : P.certsFor(p.country), m = {};
    try { m = JSON.parse(CL.ls.get(P.key("cl_v1", p.id)) || "{}") || {}; } catch (e) {}
    var pool = D.questions.filter(function (q) { return sc.indexOf(q.s) > -1 && certs.indexOf(CL.block[q.b].cert) > -1; });
    var done = pool.filter(function (q) { var r = m[q.id]; return r && r.b >= 3 && r.l; }).length;
    return done + " van " + pool.length + " De domineerde vragen.";
  }
  function exportData() {
    var d = P.data();
    return JSON.stringify({
      app: "carnetlisto", v: 1, exported: new Date().toISOString(), cur: d.cur,
      profiles: d.list.map(function (p) {
        return { id: p.id, name: p.name, country: p.country, cert: p.cert, lic: p.lic || null, v1: CL.ls.get(P.key("cl_v1", p.id)), days: CL.ls.get(P.key("cl_days", p.id)), goal: CL.ls.get(P.key("cl_goal", p.id)), exam: CL.ls.get(P.key("cl_exam", p.id)) };
      })
    });
  }
  function importData(txt) {
    var j = JSON.parse(txt), seen = {}, list = [], saved = [];
    if (!j || j.app !== "carnetlisto" || !Array.isArray(j.profiles) || !j.profiles.length || j.profiles.length > 6) throw new Error("formato");
    j.profiles.forEach(function (x) {
      if (!x || typeof x.id !== "string" || !/^p\d{1,3}$/.test(x.id) || seen[x.id]) throw new Error("perfil");
      seen[x.id] = 1;
      var rec = {}, days = {}, v1 = {}, dd = {};
      try { v1 = JSON.parse(x.v1 || "{}") || {}; dd = JSON.parse(x.days || "{}") || {}; } catch (e) {}
      Object.keys(v1).forEach(function (id) {
        var r = v1[id];
        if (CL.q[id] && Object.prototype.hasOwnProperty.call(CL.q, id) && r && typeof r === "object") {
          var n = function (v, max) { v = +v; return isFinite(v) && v >= 0 ? Math.min(Math.floor(v), max) : 0; };
          rec[id] = { b: n(r.b, 4), n: n(r.n, 1e6), c: n(r.c, 1e6), t: n(r.t, 9e15), l: r.l ? 1 : 0 };
        }
      });
      Object.keys(dd).forEach(function (k) { if (ISO.test(k) && isFinite(+dd[k]) && +dd[k] >= 0) days[k] = Math.min(Math.floor(+dd[k]), 9999); });
      list.push({ id: x.id, name: typeof x.name === "string" ? x.name.slice(0, 30) : "", country: P.country(x.country) ? x.country : null, cert: hasCert(x.cert) ? x.cert : null, lic: licValid(x.country, x.lic) });
      saved.push([x.id, rec, days, [5, 10, 20, 30].indexOf(+x.goal) > -1 ? String(+x.goal) : "", typeof x.exam === "string" && ISO.test(x.exam) ? x.exam : ""]);
    });
    var d = P.data();
    d.list.forEach(function (p) { ["cl_v1", "cl_days", "cl_goal", "cl_exam"].forEach(function (k) { CL.ls.del(P.key(k, p.id)); }); });
    saved.forEach(function (s) {
      CL.ls.set(P.key("cl_v1", s[0]), JSON.stringify(s[1])); CL.ls.set(P.key("cl_days", s[0]), JSON.stringify(s[2]));
      if (s[3]) CL.ls.set(P.key("cl_goal", s[0]), s[3]);
      if (s[4]) CL.ls.set(P.key("cl_exam", s[0]), s[4]);
    });
    d.list = list; d.cur = seen[j.cur] ? j.cur : list[0].id; P.save();
    return list.length;
  }

  function perfilPage() {
    var root = $("#perfil-root");
    if (!root) return;
    var msg = location.hash === "#restaurado" ? "Een herstelde kopie." : "";
    var countryOpts = function (sel) {
      return "<option value=\"\">zonder te kiezen</option>" + D.countries.map(function (c) { return '<option value="' + c.code + '"' + (c.code === sel ? " selected" : "") + ">" + esc(c.name) + (c.live ? "" : " (Er zijn nog geen tests)") + "</option>"; }).join("");
    };
    var certOpts = function (code, sel) {
      var c = P.country(code);
      if (c && !c.live) return "<option value=\"\">Nog geen toetsen</option>";
      return "<option value=\"\">Alle carnets</option>" + P.certsFor(code).map(function (k) { return '<option value="' + k + '"' + (k === sel ? " selected" : "") + ">" + esc(P.info(k, code).name) + "</option>"; }).join("");
    };
    var licOpts = function (code, sel) {
      var c = P.country(code);
      if (!c || !c.live || !(c.lics || []).length) return "<option value=\"\">Geen toestemming om te kiezen</option>";
      return "<option value=\"\">zonder te kiezen</option>" + c.lics.map(function (l) { return '<option value="' + l.id + '"' + (l.id === sel ? " selected" : "") + ">" + esc(l.name) + "</option>"; }).join("");
    };
    var fields = function (id, p) {
      return '<div class="fields"><div><label for="n-' + id + "\">Optie ( Optie voor optie )</label><input id=\"n-" + id + '" data-f="name" maxlength="30" autocomplete="off" value="' + esc(p.name || "") + '"></div>' +
        '<div><label for="c-' + id + "\">land</label><select id=\"c-" + id + '" data-f="country">' + countryOpts(p.country) + "</select></div>" +
        '<div><label for="k-' + id + '">Carnet</label><select id="k-' + id + '" data-f="cert">' + certOpts(p.country, p.cert) + '</select></div>' +
        '<div><label for="l-' + id + "\">Toelating tot rijden</label><select id=\"l-" + id + '" data-f="lic">' + licOpts(p.country, P.lic(p) ? p.lic : null) + "</select></div></div>";
    };
    function render() {
      var d = P.data(), list = d.list;
      root.innerHTML = (msg ? '<div class="note" role="status">' + esc(msg) + "</div>" : "") +
        '<div class="pcards">' + list.map(function (p) {
          var cur = p.id === d.cur, c = P.country(p.country);
          return '<article class="pcard' + (cur ? " cur" : "") + '" data-id="' + p.id + '"><h2>' + esc(P.label(p)) + (cur ? " <span class=\"scope ue\">In gebruik</span>" : "") + "</h2>" + fields(p.id, p) +
            '<p class="small">' + esc(stat(p)) + (c && !c.live ? ' <a href="' + CL.u.contacto + "#pedir=" + c.code + "\">Mijn carnet vragen</a>" : "") + "</p>" +
            '<div class="btns" style="margin-top:0">' + (cur ? "" : "<button type=\"button\" class=\"btn\" data-act=\"use\">Gebruik dit profiel</button>") +
            (list.length > 1 ? "<button type=\"button\" class=\"btn ghost\" data-act=\"del\">verwijderen</button>" : "") + "</div></article>";
        }).join("") + "</div>" +
        (list.length < 6 ? "<h2>Nieuwe profiel</h2><p>Eén per persoon of per carnet. elk profiel bewaart zijn eigen vooruitgang, zijn rijkdom en zijn examensdatum.</p><form class=\"tool\" id=\"nuevo\" novalidate>" + fields("new", { name: "", country: P.cur().country, cert: null, lic: null }) + "<button class=\"btn\" type=\"submit\">Het maken van een profiel</button></form>" : "<p class=\"small\">Je hebt maximaal 6 profielen bereikt.</p>") +
        "<h2>Kopie van de beveiliging</h2><p>Download een bestand met al uw profielen en de vooruitgang ervan. Om het naar een ander apparaat te overdragen, opent u deze pagina daar en herstelt u het bestand. De kopie wordt op uw apparaat gemaakt en wordt niet naar een site geüpload.</p>" +
        "<div class=\"btns\"><button type=\"button\" class=\"btn\" id=\"bk-dl\">Kopie downloaden</button><button type=\"button\" class=\"btn ghost\" id=\"bk-pick\">herstellen kopie</button></div><input type=\"file\" id=\"bk-up\" accept=\"application/json,.json\" hidden>" +
        "<p id=\"bk-msg\" role=\"status\" class=\"small\"></p><p class=\"small\">Restaureren vervangt de profielen en de vooruitgang van deze browser.</p>";
      wire();
    }
    function wire() {
      $$(".pcard", root).forEach(function (card) {
        var id = card.dataset.id, d = P.data(), p = d.list.filter(function (x) { return x.id === id; })[0];
        $$("[data-f]", card).forEach(function (el) {
          el.addEventListener("change", function () {
            if (el.dataset.f === "name") p.name = el.value.trim().slice(0, 30);
            else if (el.dataset.f === "country") {
              p.country = el.value || null;
              var cs = P.certsFor(p.country);
              if (P.country(p.country) && !P.country(p.country).live) p.cert = null;
              else if (cs.indexOf(p.cert) < 0) p.cert = cs.length === 1 ? cs[0] : null;
              p.lic = licValid(p.country, p.lic);
            } else if (el.dataset.f === "lic") {
              p.lic = licValid(p.country, el.value);
              var pl = P.lic(p);
              if (pl && pl.cert && !p.cert && P.certsFor(p.country).indexOf(pl.cert) > -1) p.cert = pl.cert;
            } else {
              p.cert = hasCert(el.value) ? el.value : null;
              var ql = P.lic(p);
              if (ql && ql.cert && ql.cert !== p.cert) p.lic = null;
            }
            P.save();
            if (id === d.cur) location.reload(); else render();
          });
        });
        var u = $("[data-act=use]", card), x = $("[data-act=del]", card);
        if (u) u.addEventListener("click", function () { P.use(id); location.reload(); });
        if (x) x.addEventListener("click", function () {
          if (confirm("verwijderen »" + P.label(p) + "» en uw vooruitgang van deze browser? kan niet worden verwijderd.")) { var wasCur = id === d.cur; P.remove(id); if (wasCur) location.reload(); else render(); }
        });
      });
      var f = $("#nuevo");
      if (f) {
        var cn = $("#c-new", f), kn = $("#k-new", f), ln = $("#l-new", f);
        cn.addEventListener("change", function () { kn.innerHTML = certOpts(cn.value || null, null); ln.innerHTML = licOpts(cn.value || null, null); });
        f.addEventListener("submit", function (e) {
          e.preventDefault();
          var code = cn.value || null, cs = P.certsFor(code), cert = hasCert(kn.value) ? kn.value : (cs.length === 1 && P.country(code) && P.country(code).live ? cs[0] : null);
          var lic = licValid(code, ln.value), ql = licOf2(code, lic);
          if (!cert && ql && ql.cert && cs.indexOf(ql.cert) > -1) cert = ql.cert;
          P.add($("#n-new", f).value.trim(), code, cert, lic);
          msg = "Klik op “Uit dit profiel” om het te wijzigen."; render();
        });
      }
      $("#bk-dl").addEventListener("click", function () {
        var a = document.createElement("a"), t = new Date().toISOString().slice(0, 10);
        a.href = URL.createObjectURL(new Blob([exportData()], { type: "application/json" }));
        a.download = "carnetlisto-copia-" + t + ".json";
        document.body.appendChild(a); a.click(); a.remove();
        setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
        $("#bk-msg").textContent = "Kopie gedownload .";
      });
      var up = $("#bk-up");
      $("#bk-pick").addEventListener("click", function () { up.click(); });
      up.addEventListener("change", function () {
        var file = up.files && up.files[0];
        if (!file) return;
        if (file.size > 2e6) { $("#bk-msg").textContent = "Het bestand is te groot om een kopie van CarnetListo te zijn."; return; }
        var rd = new FileReader();
        rd.onload = function () {
          var ok = false;
          try { var j = JSON.parse(String(rd.result)); ok = !!j && j.app === "carnetlisto" && Array.isArray(j.profiles); } catch (e) {}
          if (!ok) { $("#bk-msg").textContent = "Het kan niet worden hersteld: het bestand is geen geldig kopie van CarnetListo."; up.value = ""; return; }
          if (!confirm("Dit zal de profielen en de vooruitgang van deze browser vervangen.")) { up.value = ""; return; }
          try { importData(String(rd.result)); location.hash = "#restaurado"; location.reload(); }
          catch (e) { $("#bk-msg").textContent = "Het kan niet worden hersteld: het bestand is geen geldig kopie van CarnetListo."; }
        };
        rd.readAsText(file);
      });
    }
    render();
  }

  startPanel();
  perfilPage();
})();

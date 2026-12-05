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
      return "<fieldset class=\"cfield\"><legend>De quel pays étudiez-vous ?</legend><div class=\"cchips\">" + D.countries.map(function (c) {
        return '<label class="cchip' + (c.live ? "" : " soon") + '"><input type="radio" name="pais" value="' + c.code + '"' + (c.code === st.country ? " checked" : "") + '><span class="cc">' + esc(c.badge) + '</span><span class="cn">' + esc(c.name) + "</span></label>";
      }).join("") + "</div><p class=\"small\" style=\"margin:10px 0 0\">Borde discontinuo : il n'y a pas encore de tests pour ce pays.</p></fieldset>";
    }
    function certStep() {
      var c = P.country(st.country);
      if (!c) return "<p class=\"small\" style=\"margin:0\">Choisissez votre pays et nous vous montrons les carnets que vous pouvez pratiquer.</p>";
      if (!c.live) {
        return "<div class=\"note\" style=\"margin:0 0 14px\"><strong>Nous n’avons pas encore de tests pour " + esc(c.name) + ".</strong> Nous ajoutons seulement un pays lorsque nous pouvons contrôler chaque question avec sa norme officielle, et cette norme n'est pas la espagnole.</div>" +
          '<div class="btns" style="margin-top:0"><a class="btn" href="' + CL.u.contacto + "#pedir=" + c.code + "\">Demander mon carnet</a><button type=\"button\" class=\"btn ghost\" data-act=\"demo\">Voyez comment cela fonctionne avec l'Espagne</button></div>" +
          '<p class="small" style="margin:12px 0 0"><a href="' + CL.u.paises + "\">Pays couverts</a></p>";
      }
      var lics = c.lics || [], cur = licOf(c.code, st.lic);
      var licHtml = lics.length ? "<fieldset class=\"cfield\"><legend>Quel permis de conduire voulez-vous ?</legend><div class=\"lics\">" + lics.map(function (l) {
        return '<button type="button" class="lic' + (cur && cur.id === l.id ? " on" : "") + '" data-lic="' + l.id + '" aria-pressed="' + (cur && cur.id === l.id) + '">' + esc(l.name) + "</button>";
      }).join("") + '</div><div id="lic-info" class="licinfo" aria-live="polite">' + licInfo(c, cur) + "</div></fieldset>" : "";
      return licHtml + '<fieldset class="cfield"><legend>' + (lics.length ? "Choisissez un carnet professionnel" : "Quel carnet voulez-vous tirer ?") + '</legend><div class="picker" style="margin:0">' + P.certsFor(c.code).map(function (k) {
        var i = P.info(k, c.code);
        return '<button type="button" class="pick ' + k + '" data-cert="' + k + '"><i class="ico" aria-hidden="true"><svg viewBox="0 0 48 48" focusable="false">' + i.ico + "</svg></i><b>" + esc(i.name) + "</b><span>" + esc(i.desc) + " " + count(k, c.code) + " questions .</span></button>";
      }).join("") + "</div></fieldset>";
    }
    function licInfo(c, l) {
      if (!l) return "<p class=\"small\" style=\"margin:10px 0 0\">Choisissez un permis pour voir quels tests vous avez.</p>";
      var h = '<p style="margin:10px 0 8px"><b>' + esc(l.name) + ":</b> " + esc(l.desc) + ".</p>";
      if (l.cert && P.certsFor(c.code).indexOf(l.cert) > -1) {
        return h + "<p class=\"small\" style=\"margin:0 0 10px\">Ce qui est vrai : le test »" + esc(P.info(l.cert, c.code).name) + "« Ce ne sont pas des questions de l’examen de permis.</p><button type=\"button\" class=\"btn\" data-save=\"1\">Exercer ce test</button>";
      }
      return h + "<p class=\"small\" style=\"margin:0 0 10px\">Il n'y a pas encore de tests de ce permis. Nous le conservons sur votre profil et vous pouvez le demander.</p><div class=\"btns\" style=\"margin-top:0\"><button type=\"button\" class=\"btn\" data-save=\"1\">Garder ce permis</button><a class=\"btn ghost\" href=\"" + CL.u.contacto + "#pedir=" + c.code + "-" + l.id + "\">Demander ce test</a></div>";
    }
    function summary(p, c) {
      var i = P.info(p.cert), seen = P.pool().filter(function (q) { return CL.store.all()[q.id]; }).length;
      root.innerHTML = '<div class="start"><p class="who"><span class="cc">' + esc(c.badge) + '</span><span><b>' + esc(i.name) + '</b><br><span class="small">' + esc(c.name) + (P.lic(p) ? " · Permis " + esc(P.lic(p).name) : "") + (P.list().length > 1 ? " · " + esc(P.label(p)) : "") + "</span></span></p>" +
        '<div class="btns"><a class="btn" href="' + CL.u.test + "#" + p.cert + '-repaso">' + (seen ? "Suivez la révision" : "Commencer à s’entraîner") + '</a><a class="btn ghost" href="' + CL.u[p.cert] + "\">Voir le " + esc(i.short) + "</a></div>" +
        "<p class=\"small\" style=\"margin:14px 0 0\"><button type=\"button\" class=\"linkbtn\" id=\"chg\">Changer de pays ou de permis</button> · <a href=\"" + CL.u.perfil + "\">Mes profils</a></p></div>";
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
      root.innerHTML = '<div class="start"><p class="who"><span class="cc">' + esc(c.badge) + "</span><span><b>autorisation " + esc(l.name) + '</b><br><span class="small">' + esc(c.name) + (P.list().length > 1 ? " · " + esc(P.label(p)) : "") + "</span></span></p>" +
        "<div class=\"note\" style=\"margin:0 0 14px\"><strong>Il n'y a pas encore de tests de permis " + esc(l.name) + ".</strong> Quand il y en a, vous les verrez ici. Pendant ce temps, vous pouvez le demander, afin que nous sachions qu'il faut.</div>" +
        '<div class="btns" style="margin-top:0"><a class="btn" href="' + CL.u.contacto + "#pedir=" + c.code + "-" + l.id + "\">Demander ce test</a><button type=\"button\" class=\"btn ghost\" id=\"chg\">Changement de pays ou de permis</button></div>" +
        '<p class="small" style="margin:14px 0 0"><a href="' + CL.u.paises + "\">Pays couverts</a> · <a href=\"" + CL.u.perfil + "\">Mes profils</a></p></div>";
      $("#chg").addEventListener("click", function () { st.edit = true; render(); });
    }
    function render() {
      var p = P.cur(), c = P.country(), ok = c && c.live && p.cert && P.certs().indexOf(p.cert) > -1;
      if (ok && !st.edit) return summary(p, c);
      var pl = P.lic(p);
      if (!ok && c && c.live && pl && !pl.cert && !st.edit) return waiting(p, c, pl);
      root.innerHTML = '<div class="start">' + chips() + '<div id="cert-step">' + certStep() + "</div>" +
        (ok ? "<p class=\"small\" style=\"margin:12px 0 0\"><button type=\"button\" class=\"linkbtn\" id=\"cancel\">annuler</button></p>" : "") + "</div>";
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
    if (c && !c.live) return "Il n'y a pas encore de tests pour " + c.name + ".";
    var sc = P.scopes(p.country), certs = p.cert ? [p.cert] : P.certsFor(p.country), m = {};
    try { m = JSON.parse(CL.ls.get(P.key("cl_v1", p.id)) || "{}") || {}; } catch (e) {}
    var pool = D.questions.filter(function (q) { return sc.indexOf(q.s) > -1 && certs.indexOf(CL.block[q.b].cert) > -1; });
    var done = pool.filter(function (q) { var r = m[q.id]; return r && r.b >= 3 && r.l; }).length;
    return done + " de " + pool.length + " Questions dominantes.";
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
    var msg = location.hash === "#restaurado" ? "Une copie restaurée." : "";
    var countryOpts = function (sel) {
      return "<option value=\"\">Sans choisir</option>" + D.countries.map(function (c) { return '<option value="' + c.code + '"' + (c.code === sel ? " selected" : "") + ">" + esc(c.name) + (c.live ? "" : " (pas encore de tests)") + "</option>"; }).join("");
    };
    var certOpts = function (code, sel) {
      var c = P.country(code);
      if (c && !c.live) return "<option value=\"\">Pas encore de tests</option>";
      return "<option value=\"\">Tous les carnets</option>" + P.certsFor(code).map(function (k) { return '<option value="' + k + '"' + (k === sel ? " selected" : "") + ">" + esc(P.info(k, code).name) + "</option>"; }).join("");
    };
    var licOpts = function (code, sel) {
      var c = P.country(code);
      if (!c || !c.live || !(c.lics || []).length) return "<option value=\"\">Pas de permis à choisir</option>";
      return "<option value=\"\">Sans choisir</option>" + c.lics.map(function (l) { return '<option value="' + l.id + '"' + (l.id === sel ? " selected" : "") + ">" + esc(l.name) + "</option>"; }).join("");
    };
    var fields = function (id, p) {
      return '<div class="fields"><div><label for="n-' + id + "\">Alie (optionnel )</label><input id=\"n-" + id + '" data-f="name" maxlength="30" autocomplete="off" value="' + esc(p.name || "") + '"></div>' +
        '<div><label for="c-' + id + "\">pays</label><select id=\"c-" + id + '" data-f="country">' + countryOpts(p.country) + "</select></div>" +
        '<div><label for="k-' + id + '">Carnet</label><select id="k-' + id + '" data-f="cert">' + certOpts(p.country, p.cert) + '</select></div>' +
        '<div><label for="l-' + id + "\">permis de conduire</label><select id=\"l-" + id + '" data-f="lic">' + licOpts(p.country, P.lic(p) ? p.lic : null) + "</select></div></div>";
    };
    function render() {
      var d = P.data(), list = d.list;
      root.innerHTML = (msg ? '<div class="note" role="status">' + esc(msg) + "</div>" : "") +
        '<div class="pcards">' + list.map(function (p) {
          var cur = p.id === d.cur, c = P.country(p.country);
          return '<article class="pcard' + (cur ? " cur" : "") + '" data-id="' + p.id + '"><h2>' + esc(P.label(p)) + (cur ? " <span class=\"scope ue\">En utilisation</span>" : "") + "</h2>" + fields(p.id, p) +
            '<p class="small">' + esc(stat(p)) + (c && !c.live ? ' <a href="' + CL.u.contacto + "#pedir=" + c.code + "\">Demander mon carnet</a>" : "") + "</p>" +
            '<div class="btns" style="margin-top:0">' + (cur ? "" : "<button type=\"button\" class=\"btn\" data-act=\"use\">Utiliser ce profil</button>") +
            (list.length > 1 ? "<button type=\"button\" class=\"btn ghost\" data-act=\"del\">éliminer</button>" : "") + "</div></article>";
        }).join("") + "</div>" +
        (list.length < 6 ? "<h2>Nouveau profil</h2><p>Un par personne ou par carnet. Chaque profil garde son propre progrès, sa rangée et sa date d'examen.</p><form class=\"tool\" id=\"nuevo\" novalidate>" + fields("new", { name: "", country: P.cur().country, cert: null, lic: null }) + "<button class=\"btn\" type=\"submit\">Créer un profil</button></form>" : "<p class=\"small\">Vous avez atteint un maximum de 6 profils.</p>") +
        "<h2>Copie de sécurité</h2><p>Téléchargez un fichier avec tous vos profils et son progrès. Pour le transférer à un autre appareil, ouvrez cette page là-bas et restaurez le fichier. La copie est créée sur votre appareil et n'est pas téléchargée à aucun site.</p>" +
        "<div class=\"btns\"><button type=\"button\" class=\"btn\" id=\"bk-dl\">Télécharger une copie</button><button type=\"button\" class=\"btn ghost\" id=\"bk-pick\">Restaurer une copie</button></div><input type=\"file\" id=\"bk-up\" accept=\"application/json,.json\" hidden>" +
        "<p id=\"bk-msg\" role=\"status\" class=\"small\"></p><p class=\"small\">Restaurer remplace les profils et le progrès de ce navigateur.</p>";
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
          if (confirm("Éliminer »" + P.label(p) + "» et votre progrès de ce navigateur? ne peut pas être déconnecté.")) { var wasCur = id === d.cur; P.remove(id); if (wasCur) location.reload(); else render(); }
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
          msg = "Cliquez sur « Utiliser ce profil » pour le modifier."; render();
        });
      }
      $("#bk-dl").addEventListener("click", function () {
        var a = document.createElement("a"), t = new Date().toISOString().slice(0, 10);
        a.href = URL.createObjectURL(new Blob([exportData()], { type: "application/json" }));
        a.download = "carnetlisto-copia-" + t + ".json";
        document.body.appendChild(a); a.click(); a.remove();
        setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
        $("#bk-msg").textContent = "Une copie téléchargée.";
      });
      var up = $("#bk-up");
      $("#bk-pick").addEventListener("click", function () { up.click(); });
      up.addEventListener("change", function () {
        var file = up.files && up.files[0];
        if (!file) return;
        if (file.size > 2e6) { $("#bk-msg").textContent = "Le fichier est trop grand pour être une copie de CarnetListo."; return; }
        var rd = new FileReader();
        rd.onload = function () {
          var ok = false;
          try { var j = JSON.parse(String(rd.result)); ok = !!j && j.app === "carnetlisto" && Array.isArray(j.profiles); } catch (e) {}
          if (!ok) { $("#bk-msg").textContent = "Il n'a pas été récupéré : le fichier n'est pas une copie valide de CarnetListo."; up.value = ""; return; }
          if (!confirm("Cela remplacera les profils et le progrès de ce navigateur.")) { up.value = ""; return; }
          try { importData(String(rd.result)); location.hash = "#restaurado"; location.reload(); }
          catch (e) { $("#bk-msg").textContent = "Il n'a pas été récupéré : le fichier n'est pas une copie valide de CarnetListo."; }
        };
        rd.readAsText(file);
      });
    }
    render();
  }

  startPanel();
  perfilPage();
})();

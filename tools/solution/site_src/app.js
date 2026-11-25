/* Livre solution de Timstar. Aucun appel réseau : tout est dans la page. Les coches vivent dans localStorage (jamais envoyées). */
(function () {
  'use strict';

  var D = JSON.parse(document.getElementById('donnees').textContent);
  var NS = 'http:' + '//www.w3.org/2000/svg';
  var KEY = 'timstar-solution-v1';
  var reduit = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Etat enregistré (try/catch : le stockage peut être refusé) ---------- */
  var etat = { fait: {}, indice: {}, carte: true, filtre: 'toutes' };
  function charger() {
    try {
      var s = window.localStorage.getItem(KEY);
      if (!s) return;
      var o = JSON.parse(s);
      if (o && typeof o === 'object') {
        if (o.fait && typeof o.fait === 'object') etat.fait = o.fait;
        if (o.indice && typeof o.indice === 'object') etat.indice = o.indice;
        if (typeof o.carte === 'boolean') etat.carte = o.carte;
        if (['toutes', 'afaire', 'faites', 'lieu'].indexOf(o.filtre) >= 0) etat.filtre = o.filtre;
      }
    } catch (e) { /* stockage indisponible : on continue en mémoire */ }
  }
  function enregistrer() {
    try { window.localStorage.setItem(KEY, JSON.stringify(etat)); } catch (e) { /* tant pis */ }
  }

  /* ---------- Petits outils ---------- */
  function h(tag, props) {
    var e = document.createElement(tag), k, i;
    props = props || {};
    for (k in props) {
      if (!Object.prototype.hasOwnProperty.call(props, k)) continue;
      if (k === 'class') e.className = props[k];
      else if (k === 'text') e.textContent = props[k];
      else if (k === 'html') e.innerHTML = props[k];
      else if (k.indexOf('on') === 0) e.addEventListener(k.slice(2), props[k]);
      else if (props[k] !== false && props[k] != null) e.setAttribute(k, props[k]);
    }
    for (i = 2; i < arguments.length; i++) if (arguments[i]) e.appendChild(arguments[i]);
    return e;
  }
  function sv(tag, props) {
    var e = document.createElementNS(NS, tag), k, i;
    props = props || {};
    for (k in props) if (Object.prototype.hasOwnProperty.call(props, k)) {
      if (k === 'text') e.textContent = props[k]; else e.setAttribute(k, props[k]);
    }
    for (i = 2; i < arguments.length; i++) if (arguments[i]) e.appendChild(arguments[i]);
    return e;
  }
  function norm(s) { return String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); }
  function vider(e) { while (e.firstChild) e.removeChild(e.firstChild); }
  function $(id) { return document.getElementById(id); }

  var M = D.missions, EP = D.episodes, N = {}, i;
  D.carte.noeuds.forEach(function (n) { N[n.id] = n; });
  var comptees = [];
  EP.forEach(function (e) { if (e.n > 0) e.missions.forEach(function (s) { comptees.push(s); }); });
  var TOTAL = comptees.length;
  var SEUIL = Math.floor((TOTAL * D.pct + 99) / 100);   /* 70 % du total, arrondi au-dessus */
  var epDeMission = {};
  EP.forEach(function (e) { e.missions.forEach(function (s) { epDeMission[s] = e; }); });

  function faites() { var n = 0; comptees.forEach(function (s) { if (etat.fait[s]) n++; }); return n; }
  function epFini(e) { return e.n > 0 && e.missions.every(function (s) { return etat.fait[s]; }); }
  function epsFinis() { return EP.filter(epFini).map(function (e) { return e.n; }); }

  /* ---------- Graphe de la carte (chemin le plus court entre deux lieux) ---------- */
  var VOISINS = {};
  D.carte.liens.forEach(function (l) {
    (VOISINS[l.a] = VOISINS[l.a] || []).push(l.b);
    (VOISINS[l.b] = VOISINS[l.b] || []).push(l.a);
  });
  function plusCourt(a, b) {
    if (a === b) return [a];
    var prev = {}, file = [a], vu = {}, x, v, j;
    vu[a] = true;
    while (file.length) {
      x = file.shift();
      if (x === b) break;
      v = VOISINS[x] || [];
      for (j = 0; j < v.length; j++) if (!vu[v[j]]) { vu[v[j]] = true; prev[v[j]] = x; file.push(v[j]); }
    }
    if (!vu[b]) return [b];
    var chemin = [b];
    while (chemin[0] !== a) chemin.unshift(prev[chemin[0]]);
    return chemin;
  }
  function centre(id) { var n = N[id]; return [n.x + n.w / 2, n.y + n.h / 2]; }
  function pointsDe(ids) {
    var pts = [centre(ids[0])], k, l, j, via;
    for (k = 1; k < ids.length; k++) {
      via = null;
      for (j = 0; j < D.carte.liens.length; j++) {
        l = D.carte.liens[j];
        if (l.via && l.a === ids[k - 1] && l.b === ids[k]) via = l.via;
        else if (l.via && l.b === ids[k - 1] && l.a === ids[k]) via = l.via.slice().reverse();
      }
      if (via) via.forEach(function (p) { pts.push(p); });
      pts.push(centre(ids[k]));
    }
    return pts;
  }

  /* ---------- Carte SVG ---------- */
  function etatLieu(id) {
    var ms = N[id].missions;
    if (!ms.length) return '';
    return ms.every(function (s) { return etat.fait[s]; }) ? 'fait' : 'todo';
  }
  function spriteSvg() {
    var g = sv('g', { 'class': 'sprite' }), dedans = sv('g', { transform: 'translate(-6,-17) scale(1.15)' });
    function r(c, x, y, w, hh) { return sv('rect', { 'class': c, x: x, y: y, width: w, height: hh }); }
    dedans.appendChild(sv('ellipse', { 'class': 'ombre-sprite', cx: 5, cy: 14.6, rx: 4.5, ry: 1.2 }));
    dedans.appendChild(r('cheveux', 2, 0, 6, 2));
    dedans.appendChild(r('peau', 2, 2, 6, 4));
    dedans.appendChild(r('cheveux', 7, 2, 1, 2));
    dedans.appendChild(r('haut', 2, 6, 6, 5));
    dedans.appendChild(r('peau', 1, 6, 1, 4));
    dedans.appendChild(r('peau', 8, 6, 1, 4));
    var p1 = sv('g', { 'class': 'pas1' }), p2 = sv('g', { 'class': 'pas2' });
    p1.appendChild(r('bas', 2, 11, 2, 3)); p1.appendChild(r('bas', 6, 11, 2, 3));
    p2.appendChild(r('bas', 3, 11, 2, 3)); p2.appendChild(r('bas', 5, 11, 2, 2));
    dedans.appendChild(p1); dedans.appendChild(p2);
    dedans.appendChild(sv('rect', { x: 6, y: 3, width: 1, height: 1, fill: '#101510' }));
    g.appendChild(dedans);
    g.dedans = dedans; g.p = [p1, p2];
    return g;
  }
  function etiquette(label) {
    if (label.length <= 12) return [label];
    var mid = label.length / 2, best = -1, k;
    for (k = 0; k < label.length; k++) if (label[k] === ' ' && (best < 0 || Math.abs(k - mid) < Math.abs(best - mid))) best = k;
    return best < 0 ? [label] : [label.slice(0, best), label.slice(best + 1)];
  }

  function creerCarte(opt) {
    opt = opt || {};
    var C = D.carte, svg = sv('svg', { viewBox: '0 0 ' + C.w + ' ' + C.h, role: opt.mini ? 'img' : 'group',
      'aria-label': opt.mini ? 'Chemin à pied sur la carte' : 'Carte du village : touche un lieu' });
    var nodes = {}, carte = { svg: svg, nodes: nodes, pos: C.depart, anim: 0, mini: !!opt.mini };
    C.panneaux.forEach(function (p) {
      svg.appendChild(sv('rect', { 'class': 'pan-fond', x: 3.5, y: p.y, width: C.w - 7, height: p.h }));
      svg.appendChild(sv('text', { 'class': 'pan-titre', x: 10, y: p.y + 11, text: p.titre }));
    });
    C.liens.forEach(function (l) {
      var a = centre(l.a), b = centre(l.b), pts = [a].concat(l.via || [], [b]);
      svg.appendChild(sv('polyline', { 'class': 'lien', points: pts.map(function (p) { return p.join(','); }).join(' ') }));
    });
    carte.piste = sv('path', { 'class': 'piste', d: '' });
    carte.piste.style.display = 'none';
    svg.appendChild(carte.piste);
    C.noeuds.forEach(function (n) {
      var g = sv('g', { 'class': 'noeud' + (n.voisin ? ' voisin' : ''), 'data-id': n.id });
      g.appendChild(sv('rect', { 'class': 'n-fond', x: n.x, y: n.y, width: n.w, height: n.h }));
      var lignes = etiquette(n.label), k;
      for (k = 0; k < lignes.length; k++) {
        g.appendChild(sv('text', { x: n.x + n.w / 2, y: n.y + n.h / 2 + (lignes.length === 1 ? 3.4 : (k === 0 ? -2 : 8.4)), text: lignes[k] }));
      }
      if (!opt.mini && n.missions.length) {
        var nb = sv('g', { 'class': 'n-nb' });
        nb.appendChild(sv('circle', { cx: n.x + n.w - 3, cy: n.y + 3, r: 7.5 }));
        nb.appendChild(sv('text', { x: n.x + n.w - 3, y: n.y + 6.2, text: n.missions.length }));
        g.appendChild(nb);
      }
      if (!opt.mini) {
        g.setAttribute('tabindex', '0'); g.setAttribute('role', 'button');
        g.setAttribute('aria-label', n.nom + ', ' + (n.missions.length ? n.missions.length + (n.missions.length > 1 ? ' missions' : ' mission') : 'pas de mission'));
        g.addEventListener('click', function () { if (opt.onPick) opt.onPick(n.id); });
        g.addEventListener('keydown', function (ev) {
          if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); if (opt.onPick) opt.onPick(n.id); }
        });
      }
      nodes[n.id] = g; svg.appendChild(g);
    });
    carte.sprite = spriteSvg();
    svg.appendChild(carte.sprite);
    placer(carte, carte.pos);
    majCarte(carte);
    return carte;
  }
  function majCarte(carte) {
    D.carte.noeuds.forEach(function (n) {
      var g = carte.nodes[n.id], e = carte.mini ? '' : etatLieu(n.id);
      g.setAttribute('class', 'noeud' + (n.voisin ? ' voisin' : '') + (e ? ' ' + e : '') + (carte.choisi === n.id ? ' choisi' : '') +
        (carte.surChemin ? (carte.surChemin.indexOf(n.id) >= 0 ? ' sur' : ' hors') : ''));
    });
  }
  function placer(carte, id) {
    var c = centre(id);
    carte.sprite.setAttribute('transform', 'translate(' + (c[0] + 24) + ',' + (c[1] + 10) + ')');
    carte.pos = id;
  }
  function marcher(carte, ids, fin) {
    if (carte.anim) { window.cancelAnimationFrame(carte.anim); carte.anim = 0; }
    var but = ids[ids.length - 1];
    if (ids.length < 2) { carte.piste.style.display = 'none'; placer(carte, but); if (fin) fin(); return; }
    var pts = pointsDe(ids);
    carte.piste.setAttribute('d', 'M' + pts.map(function (p) { return p[0] + ' ' + p[1]; }).join(' L'));
    carte.piste.style.display = '';
    carte.piste.setAttribute('class', 'piste piste-a');
    if (reduit) { placer(carte, but); carte.piste.setAttribute('class', 'piste'); if (fin) fin(); return; }
    var longueur = carte.piste.getTotalLength(), duree = Math.min(4500, 600 + longueur * 8), t0 = null, avant = pts[0][0];
    carte.pos = but;
    function pas(t) {
      if (t0 === null) t0 = t;
      var k = Math.min(1, (t - t0) / duree), p = carte.piste.getPointAtLength(longueur * k);
      carte.sprite.setAttribute('transform', 'translate(' + (p.x + 24) + ',' + (p.y + 10) + ')');
      if (Math.abs(p.x - avant) > 0.4) {
        carte.sprite.dedans.setAttribute('transform', p.x < avant ? 'translate(6,-17) scale(-1.15,1.15)' : 'translate(-6,-17) scale(1.15)');
      }
      avant = p.x;
      var f = Math.floor((t - t0) / 140) % 2;
      carte.sprite.p[0].style.display = f ? 'none' : ''; carte.sprite.p[1].style.display = f ? 'inline' : 'none';
      if (k < 1) carte.anim = window.requestAnimationFrame(pas);
      else {
        carte.anim = 0; carte.sprite.p[0].style.display = ''; carte.sprite.p[1].style.display = 'none';
        carte.piste.setAttribute('class', 'piste');
        if (fin) fin();
      }
    }
    carte.anim = window.requestAnimationFrame(pas);
  }

  /* ---------- Cartes de missions ---------- */
  var coche = function () {
    return sv('svg', { viewBox: '0 0 32 32', 'aria-hidden': 'true' },
      sv('rect', { 'class': 'case', x: 3, y: 3, width: 26, height: 26 }),
      sv('polyline', { 'class': 'tic', points: '9,17 14,22 23,10' }));
  };
  function carteMission(m, opt) {
    opt = opt || {};
    var fait = !!etat.fait[m.slug];
    var bouton = h('button', { type: 'button', 'class': 'coche', 'aria-pressed': fait ? 'true' : 'false',
      'aria-label': (fait ? 'Mission faite : ' : 'Marquer comme faite : ') + m.titre, 'data-coche': m.slug,
      onclick: function () { basculer(m.slug); } });
    bouton.appendChild(coche());
    var corps = h('a', { 'class': 'carte-corps', href: '#/m/' + m.slug, onclick: function () { memoScroll = window.scrollY; } },
      h('span', { 'class': 'carte-txt' },
        h('span', { 'class': 'carte-titre', text: m.titre }),
        h('span', { 'class': 'carte-sous', text: m.lieuNom + ' · ' + m.perso })),
      h('span', { 'class': 'chevron', 'aria-hidden': 'true' }));
    return h('li', { 'class': 'carte-m' + (fait ? ' faite' : ''), 'data-slug': m.slug }, bouton, corps);
  }

  /* ---------- Progression ---------- */
  function majProgres() {
    var n = faites(), fin = n >= SEUIL, bloc = $('progres'), pct = TOTAL ? Math.round(n * 100 / TOTAL) : 0;
    vider(bloc);
    bloc.className = 'progres' + (fin ? ' fin' : '');
    bloc.appendChild(h('h2', { 'class': 'pixel petit', text: 'Ta progression' }));
    bloc.appendChild(h('div', { 'class': 'prog-nombre', text: n + ' sur ' + TOTAL + ' missions' }));
    var barre = h('div', { 'class': 'barre', role: 'progressbar', 'aria-valuemin': '0', 'aria-valuemax': String(TOTAL),
      'aria-valuenow': String(n), 'aria-label': 'Missions faites' });
    barre.appendChild(h('i', { style: 'width:' + pct + '%' }));
    barre.appendChild(h('b', { style: 'left:calc(' + (SEUIL * 100 / TOTAL) + '% - 1px)', title: 'La fin', 'aria-hidden': 'true' }));
    bloc.appendChild(barre);
    bloc.appendChild(h('p', { 'class': 'prog-fin', text: 'La fin arrive à ' + SEUIL + ' missions' + (fin ? '' : ' (encore ' + (SEUIL - n) + ')') }));
    if (fin) {
      bloc.appendChild(h('p', { 'class': 'message-fin',
        text: 'Bravo ! Avec ' + n + ' missions, la fin du jeu est gagnée. Tu peux continuer : les autres missions t’attendent.' }));
    }
    var liste = h('ul', { 'class': 'badges', 'aria-label': 'Badges des épisodes' });
    EP.forEach(function (e) {
      if (e.n === 0) return;
      var gagne = epFini(e);
      var b = h('li', { 'class': 'badge' + (gagne ? ' gagne' : ''), title: 'Épisode ' + e.n + ' : ' + e.titre,
        'aria-label': 'Épisode ' + e.n + ', ' + e.titre + (gagne ? ' : badge gagné' : ' : pas encore') });
      var etoile = sv('svg', { viewBox: '0 0 32 32', 'aria-hidden': 'true' },
        sv('polygon', { points: '16,2 20,12 31,12 22,19 25,30 16,23 7,30 10,19 1,12 12,12', 'stroke-width': '1.5' }));
      b.appendChild(etoile); b.appendChild(h('span', { text: String(e.n) }));
      liste.appendChild(b);
    });
    bloc.appendChild(liste);
    bloc.appendChild(h('p', { 'class': 'badge-aide', text: 'Un badge par épisode terminé.' }));
  }

  /* ---------- Liste ---------- */
  var recherche = '', memoScroll = 0;
  function correspond(m) {
    var f = etat.filtre, ok = etat.fait[m.slug];
    if (f === 'afaire' && ok) return false;
    if (f === 'faites' && !ok) return false;
    if (!recherche) return true;
    var texte = norm([m.titre, m.lieuNom, m.perso, m.qui, (epDeMission[m.slug] || {}).titre, m.etapes.join(' ')].join(' '));
    return recherche.split(/\s+/).every(function (mot) { return texte.indexOf(mot) >= 0; });
  }
  function groupe(titre, quand, ms, tous, badge) {
    var tete = h('div', { 'class': 'groupe-tete' },
      h('h2', { 'class': 'pixel petit' }, document.createTextNode(titre), quand ? h('span', { 'class': 'quand', text: quand }) : null));
    if (badge) tete.appendChild(h('span', { 'class': 'groupe-badge', text: '★ Badge' }));
    if (tous) tete.appendChild(h('span', { 'class': 'groupe-compte', text: tous }));
    var ul = h('ul', { 'class': 'liste' });
    ms.forEach(function (m) { ul.appendChild(carteMission(m)); });
    return h('section', { 'class': 'groupe' }, tete, ul);
  }
  function majListe() {
    var zone = $('cartes'), vus = 0, focus = document.activeElement && document.activeElement.getAttribute && document.activeElement.getAttribute('data-coche');
    vider(zone);
    if (etat.filtre === 'lieu') {
      D.carte.noeuds.forEach(function (n) {
        var ms = [];
        Object.keys(M).forEach(function (s) { if (M[s].lieu === n.id && correspond(M[s])) ms.push(M[s]); });
        if (!ms.length) return;
        vus += ms.length;
        var tous = Object.keys(M).filter(function (s) { return M[s].lieu === n.id; });
        zone.appendChild(groupe(n.nom, '', ms, tous.filter(function (s) { return etat.fait[s]; }).length + '/' + tous.length));
      });
    } else {
      EP.forEach(function (e) {
        var ms = e.missions.map(function (s) { return M[s]; }).filter(correspond);
        if (!ms.length) return;
        vus += ms.length;
        var nb = e.missions.filter(function (s) { return etat.fait[s]; }).length;
        zone.appendChild(groupe(e.n ? 'Épisode ' + e.n + ' · ' + e.titre : e.titre, e.quand, ms,
          nb + '/' + e.missions.length, epFini(e)));
      });
    }
    if (!vus) {
      zone.appendChild(h('p', { 'class': 'aucun', text: etat.filtre === 'faites' && !recherche ? 'Aucune mission faite pour l’instant.' :
        (etat.filtre === 'afaire' && !recherche ? 'Tout est fait : bravo !' : 'Aucune mission trouvée.') }));
    }
    if (focus) { var b = zone.querySelector('[data-coche="' + focus + '"]'); if (b) b.focus(); }
    Array.prototype.forEach.call(document.querySelectorAll('.filtres button'), function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-filtre') === etat.filtre ? 'true' : 'false');
    });
  }

  /* ---------- Carte de la page d'accueil ---------- */
  var carteAccueil = null, lieuChoisi = null;
  function majLieu() {
    var zone = $('lieu-liste');
    vider(zone);
    if (!lieuChoisi) return;
    var n = N[lieuChoisi], ul = h('ul', { 'class': 'liste' });
    zone.appendChild(h('h3', { text: n.nom }));
    if (!n.missions.length) { zone.appendChild(h('p', { 'class': 'vide', text: 'Pas de mission ici : c’est un lieu de passage.' })); return; }
    n.missions.forEach(function (s) { ul.appendChild(carteMission(M[s])); });
    zone.appendChild(ul);
  }
  function choisirLieu(id) {
    lieuChoisi = id;
    carteAccueil.choisi = id;
    marcher(carteAccueil, plusCourt(carteAccueil.pos, id));
    majCarte(carteAccueil);
    majLieu();
  }

  /* ---------- Faire / défaire une mission ---------- */
  function basculer(slug) {
    var avantEps = epsFinis(), avantFin = faites() >= SEUIL;
    if (etat.fait[slug]) delete etat.fait[slug]; else etat.fait[slug] = true;
    enregistrer();
    majTout();
    var apresEps = epsFinis(), apresFin = faites() >= SEUIL;
    if (!avantFin && apresFin) message('Bravo ! ' + faites() + ' missions : la fin du jeu est gagnée !');
    else {
      var nouveaux = apresEps.filter(function (n) { return avantEps.indexOf(n) < 0; });
      if (nouveaux.length) {
        var e = EP.filter(function (x) { return x.n === nouveaux[0]; })[0];
        message('Badge gagné : épisode ' + e.n + ', ' + e.titre + ' !');
      }
    }
  }
  var toastT = 0;
  function message(t) {
    var el = $('toast');
    el.textContent = t; el.className = 'on';
    window.clearTimeout(toastT);
    toastT = window.setTimeout(function () { el.className = ''; }, 4200);
  }
  function majTout() {
    majProgres(); majListe(); majLieu();
    if (carteAccueil) majCarte(carteAccueil);
    if (pageMission) pageMission.maj();
  }

  /* ---------- Zoom des captures ---------- */
  var retourFocus = null;
  function ouvrirZoom(src, legende, depuis) {
    retourFocus = depuis;
    $('zoom-img').src = src; $('zoom-img').alt = legende; $('zoom-legende').textContent = legende;
    $('zoom').hidden = false; $('zoom-ferme').focus();
  }
  function fermerZoom() {
    $('zoom').hidden = true; $('zoom-img').removeAttribute('src');
    if (retourFocus && document.contains(retourFocus)) retourFocus.focus();
  }

  /* ---------- Page d'une mission ---------- */
  var pageMission = null;
  function cadre(carte, ids) {
    var xs = [], ys = [], pts = pointsDe(ids), j;
    ids.forEach(function (id) { var n = N[id]; xs.push(n.x, n.x + n.w); ys.push(n.y, n.y + n.h); });
    pts.forEach(function (p) { xs.push(p[0]); ys.push(p[1]); });
    var x0 = Math.min.apply(null, xs) - 18, x1 = Math.max.apply(null, xs) + 18, y0 = Math.min.apply(null, ys) - 18, y1 = Math.max.apply(null, ys) + 18;
    if (x1 - x0 < 270) { var cx = (x0 + x1) / 2; x0 = cx - 135; x1 = cx + 135; }
    if (y1 - y0 < 110) { var cy = (y0 + y1) / 2; y0 = cy - 55; y1 = cy + 55; }
    x0 = Math.max(0, Math.min(x0, D.carte.w - (x1 - x0))); y0 = Math.max(0, y0);
    for (j = 0; j < 1; j++) carte.svg.setAttribute('viewBox', x0 + ' ' + y0 + ' ' + (x1 - x0) + ' ' + (y1 - y0));
  }
  function afficherMission(slug) {
    var m = M[slug], e = epDeMission[slug];
    var vue = $('vue-mission');
    vider(vue);
    document.title = m.titre + ' · Livre solution de Timstar';
    var titre = h('h1', { 'class': 'pixel m-titre', tabindex: '-1', text: m.titre });
    var bFait = h('button', { type: 'button', 'class': 'm-fait', onclick: function () { basculer(slug); } });
    var carteBloc = h('div', { 'class': 'mini' });
    var legende = h('p', { 'class': 'note' });
    var mini = creerCarte({ mini: true });
    var chemin = m.chemin.length ? m.chemin : [D.carte.depart];
    mini.surChemin = chemin; majCarte(mini);
    cadre(mini, chemin);
    carteBloc.appendChild(mini.svg);
    var rejouer = h('button', { type: 'button', 'class': 'lien-bouton', text: 'Rejouer la marche', onclick: function () {
      placer(mini, chemin[0]); marcher(mini, chemin);
    } });
    if (chemin.length > 1) legende.textContent = 'Le trait en pointillés montre le chemin à pied depuis le parvis du collège.';
    else legende.textContent = 'Ça se passe ici : ' + m.lieuNom + '.';
    var zoneIndices = h('div', { 'class': 'indices' });

    function niveau() { return etat.indice[slug] || 0; }
    function fixer(n) { if (n) etat.indice[slug] = n; else delete etat.indice[slug]; enregistrer(); majIndices(); }
    function boite(titreB) { var b = h('section', { 'class': 'indice' }, h('h2', { 'class': 'pixel petit', text: titreB })); return b; }
    function majIndices() {
      var n = niveau();
      vider(zoneIndices);
      if (n === 0) {
        zoneIndices.appendChild(h('button', { type: 'button', 'class': 'btn-indice', text: 'Un petit indice', onclick: function () { fixer(1); } }));
        return;
      }
      var b1 = boite('Petit indice');
      b1.appendChild(h('p', { html: '<strong>Qui la propose :</strong> ' + escapeHtml(m.qui) }));
      zoneIndices.appendChild(b1);
      if (n >= 2) {
        var b2 = boite('Le lieu');
        if (m.cheminTxt && m.cheminTxt.length) {
          b2.appendChild(h('p', { text: 'Le chemin à pied depuis le parvis du collège :' }));
          b2.appendChild(listeChemin(m.cheminTxt[0]));
          if (m.cheminTxt[1]) {
            b2.appendChild(h('p', { text: 'Pendant la mission, tu passes ensuite par :' }));
            b2.appendChild(listeChemin(m.cheminTxt[1]));
          }
        } else b2.appendChild(h('p', { text: m.lieuNom }));
        zoneIndices.appendChild(b2);
      }
      if (n >= 3) {
        var b3 = boite('Solution complète');
        var ol = h('ol');
        m.etapes.forEach(function (t) { ol.appendChild(h('li', { html: t })); });
        b3.appendChild(ol);
        if (m.savoir.length) {
          b3.appendChild(h('p', { html: '<strong>À savoir</strong>' }));
          var ul = h('ul');
          m.savoir.forEach(function (t) { ul.appendChild(h('li', { html: t })); });
          b3.appendChild(ul);
        }
        if (m.recompense) b3.appendChild(h('p', { 'class': 'recompense', text: 'À la fin : ' + m.recompense + '.' }));
        zoneIndices.appendChild(b3);
        if (m.caps.length) {
          var b4 = boite('Captures'), fig = h('div', { 'class': 'captures' });
          b4.appendChild(h('p', { 'class': 'loupe', text: 'Touche une image pour l’agrandir.' }));
          m.caps.forEach(function (c) {
            var img = h('img', { src: c.src, alt: c.alt, loading: 'lazy', width: '480', height: '432' });
            var bt = h('button', { type: 'button', 'aria-label': 'Agrandir : ' + c.alt });
            bt.addEventListener('click', function () { ouvrirZoom(c.src, c.alt, bt); });
            bt.appendChild(img);
            fig.appendChild(h('figure', null, bt, h('figcaption', { text: c.alt })));
          });
          b4.appendChild(fig);
          zoneIndices.appendChild(b4);
        }
      }
      if (n < 3) {
        zoneIndices.appendChild(h('button', { type: 'button', 'class': 'btn-indice',
          text: n === 1 ? 'Un indice de plus : le lieu' : 'Voir la solution complète', onclick: function () { fixer(n + 1); } }));
      }
      zoneIndices.appendChild(h('button', { type: 'button', 'class': 'lien-bouton', text: 'Cacher les indices', onclick: function () { fixer(0); } }));
    }
    function majBouton() {
      var f = !!etat.fait[slug];
      bFait.setAttribute('aria-pressed', f ? 'true' : 'false');
      bFait.textContent = f ? '✓ Mission faite (toucher pour annuler)' : 'J’ai fini cette mission';
    }
    vue.appendChild(h('a', { 'class': 'retour', href: '#/', text: '← Toutes les missions' }));
    vue.appendChild(h('p', { 'class': 'm-ep', text: e.n ? 'Épisode ' + e.n + ' · ' + e.titre : e.titre }));
    vue.appendChild(titre);
    vue.appendChild(h('p', { 'class': 'm-qui', text: m.lieuNom + ' · ' + m.perso }));
    vue.appendChild(bFait);
    vue.appendChild(carteBloc);
    vue.appendChild(legende);
    if (chemin.length > 1) vue.appendChild(rejouer);
    vue.appendChild(zoneIndices);
    pageMission = { maj: majBouton, mini: mini };
    majBouton(); majIndices();
    marcher(mini, chemin);
    return titre;
  }
  function listeChemin(noms) {
    var ul = h('ul', { 'class': 'chemin' });
    noms.forEach(function (t) { ul.appendChild(h('li', null, h('span', { text: t }))); });
    return ul;
  }
  function escapeHtml(t) {
    return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  /* ---------- Navigation (adresse #/m/nom, marche sans serveur) ---------- */
  function route() {
    var m = /^#\/m\/([\w-]+)$/.exec(window.location.hash || '');
    if (m && M[m[1]]) {
      $('vue-liste').hidden = true; $('vue-mission').hidden = false;
      if (pageMission && pageMission.mini && pageMission.mini.anim) window.cancelAnimationFrame(pageMission.mini.anim);
      var titre = afficherMission(m[1]);
      window.scrollTo(0, 0);
      titre.focus({ preventScroll: true });
    } else {
      if (pageMission && pageMission.mini && pageMission.mini.anim) window.cancelAnimationFrame(pageMission.mini.anim);
      pageMission = null;
      document.title = 'Livre solution de Timstar';
      $('vue-mission').hidden = true; vider($('vue-mission')); $('vue-liste').hidden = false;
      majTout();
      window.scrollTo(0, memoScroll);
    }
  }

  /* ---------- Démarrage ---------- */
  function demarrer() {
    charger();
    carteAccueil = creerCarte({ onPick: choisirLieu });
    $('carte').appendChild(carteAccueil.svg);
    function carteOuverte() {
      $('carte-corps').hidden = !etat.carte;
      $('carte-bascule').textContent = etat.carte ? 'Replier' : 'Ouvrir';
      $('carte-bascule').setAttribute('aria-expanded', etat.carte ? 'true' : 'false');
    }
    carteOuverte();
    $('carte-bascule').addEventListener('click', function () { etat.carte = !etat.carte; enregistrer(); carteOuverte(); });
    $('q').addEventListener('input', function (ev) { recherche = norm(ev.target.value).trim(); majListe(); });
    Array.prototype.forEach.call(document.querySelectorAll('.filtres button'), function (b) {
      b.addEventListener('click', function () { etat.filtre = b.getAttribute('data-filtre'); enregistrer(); majListe(); });
    });
    $('reinit').addEventListener('click', function () {
      if (window.confirm('Effacer toutes tes coches et tes indices ?')) {
        etat.fait = {}; etat.indice = {}; enregistrer(); majTout();
      }
    });
    $('zoom').addEventListener('click', fermerZoom);
    document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && !$('zoom').hidden) fermerZoom(); });
    window.addEventListener('hashchange', route);
    route();
  }
  demarrer();
})();

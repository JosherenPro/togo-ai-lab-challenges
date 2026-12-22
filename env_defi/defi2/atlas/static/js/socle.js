/* Atlas · Données, tracé des figures, utilitaires, état et contrôles. */
/* Atlas Énergie-Forêt Togo — rendu du tableau de bord.
   `DATA` n'est plus écrit ici : le serveur l'injecte dans la page, calculé à la
   lecture des six fichiers de `opendata_togo/`. Voir app/donnees/. */
const DATA = window.ATLAS_DATA;
/* Les 40 KPI du dictionnaire : /api/kpi */
const K = window.ATLAS_KPI;

/* ============================================================
   Atlas Énergie-Forêt Togo — rendu
   Aucune dépendance externe. Les couleurs sont lues via les
   jetons CSS : le changement de thème n'exige aucun re-rendu.
   ============================================================ */

/* L'inventaire vient du serveur, lu dans 05_emissions_GES_secteur_gaz_2018.csv
   et contrôlé à l'additivité avant d'être servi (voir app/donnees/ges.py). */
const GES = DATA.ges.secteurs;
const GES_LONG = DATA.ges.longs;
const GES_TOTAL = DATA.ges.total;
/* Population de l'année d'inventaire, pour la conversion « kg / hab. ». Elle est
   lue dans la série démographique, jamais recopiée. */
const POP2018 = (() => {
  const i = DATA.pop.y.indexOf(DATA.ges.annee);
  return i >= 0 ? DATA.pop.v[i] : DATA.pop.v[DATA.pop.v.length - 1];
})();

/* ---------- tracé des figures ----------
   Les figures sont construites côté serveur par les modules d'axe — les mêmes
   que ceux des notebooks — et demandées ici par l'identifiant de leur
   conteneur. Le client ne recalcule aucune valeur : il passe l'état des
   filtres, il reçoit la figure. */

/* Le filtre « gaz » de la page carbone n'a pas le même vocabulaire des deux
   côtés : la page parle en symboles, le module d'axe en clés courtes. */
const GAZ_API = { Total: 'total', CO2: 'co2', CH4: 'ch4', N2O: 'n2o' };
/* L'état des trois filtres de la page Cartographie, sous la forme attendue par
   l'API. Il sert trois figures : les recopier les ferait diverger. */
const FILTRES_CARTO = () => ({ region: S.carto.region, min: S.carto.min,
                               undoc: S.carto.undoc ? 1 : 0,
                               stations: S.carto.stations ? 1 : 0 });

const PLOTLY_CONFIG = {
  displayModeBar: false, responsive: true, doubleClick: 'reset',
  scrollZoom: false, showTips: false
};

/* Une requête par conteneur à la fois. Sans cela, deux changements de filtre
   rapprochés peuvent revenir dans le désordre et laisser affichée la figure du
   filtre précédent. */
const _enCours = new Map();

/* Compte les figures en vol pour la page courante. Le voile se lève quand il
   retombe à zéro — c'est-à-dire quand tout est dessiné, et pas au bout d'un
   délai fixe qui serait tantôt trop court, tantôt une lenteur gratuite. */
let _enVol = 0;
let _finAttente = null;

function attendre(delta) {
  _enVol = Math.max(0, _enVol + delta);
  if (_enVol > 0) return;
  clearTimeout(_finAttente);
  // court sursis : une figure servie en 30 ms ferait clignoter le voile
  _finAttente = setTimeout(() => { if (_enVol === 0) voileAttente(false); }, 140);
}

function voileAttente(actif) {
  const zone = document.querySelector('.main') || document.body;
  let voile = zone.querySelector(':scope > .attente');
  if (!voile) {
    voile = document.createElement('div');
    voile.className = 'attente';
    voile.setAttribute('role', 'status');
    voile.setAttribute('aria-live', 'polite');
    voile.innerHTML = '<div class="rouet" aria-hidden="true"></div>'
      + '<div class="dit">Chargement des figures…</div>';
    if (getComputedStyle(zone).position === 'static') zone.style.position = 'relative';
    zone.appendChild(voile);
  }
  voile.classList.toggle('visible', actif);
  voile.setAttribute('aria-busy', actif ? 'true' : 'false');
}

function themeActif() {
  const pose = document.documentElement.getAttribute('data-theme');
  if (pose) return pose;
  return matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
}

async function tracer(hostId, params = {}) {
  const host = $(hostId);
  if (!host) return;
  const q = new URLSearchParams({ ...params, theme: themeActif() });

  const precedent = _enCours.get(hostId);
  if (precedent) precedent.abort();
  const controleur = new AbortController();
  _enCours.set(hostId, controleur);

  host.classList.add('chargement');
  attendre(+1);
  try {
    const reponse = await fetch(`api/figure/${hostId}?${q}`, { signal: controleur.signal });
    if (!reponse.ok) throw new Error(`${reponse.status}`);
    const fig = await reponse.json();
    // la hauteur demandee devient un plancher CSS ; au-dela, la figure prend
    // toute la hauteur que la carte lui laisse
    if (params.h) host.style.minHeight = params.h + 'px';
    const mise = { ...fig.layout, height: undefined, autosize: true };
    host.querySelector('.fig-erreur')?.remove();
    await Plotly.react(host, fig.data, mise, PLOTLY_CONFIG);
    const titre = host.closest('.panel')?.querySelector('.panel-title');
    if (titre) {
      host.setAttribute('role', 'img');
      host.setAttribute('aria-label', 'Graphique : ' + [...titre.childNodes]
        .filter(n => !n.classList?.contains('aide')).map(n => n.textContent).join('').trim());
    }
  } catch (e) {
    if (e.name === 'AbortError') return;      // remplacée par une demande plus récente
    Plotly.purge(host);                       // sinon react croit la figure encore là
    host.innerHTML = `<div class="fig-erreur">Figure indisponible (${e.message}).</div>`;
  } finally {
    host.classList.remove('chargement');
    if (_enCours.get(hostId) === controleur) _enCours.delete(hostId);
    attendre(-1);
  }
}

/* ---------- utilitaires ---------- */
const nf = (v, d = 0) => v.toLocaleString('fr-FR', { minimumFractionDigits: d, maximumFractionDigits: d }).replace(/ /g, ' ');
const $ = id => document.getElementById(id);






/* ============================================================
   État, filtres et rendu des pages
   ============================================================ */
const S = {
  overview: { year: 2022, vue: 'carte', page: 0 },
  elec: { from: 1998, to: 2022, annee: 2022 },
  bio: { ind: 'biomass', annee: 2021 },
  carbone: { gaz: 'Total', unite: 'Gg' },
  climat: { station: 'Lomé', mesure: 'max', croise: 'ce' },
  carto: { region: 'Toutes', min: 0, undoc: false, page: 0, stations: true },
  reco: { horizon: 2030 }
};

const PAGES = {
  overview: { eyebrow: 'Synthèse nationale', title: "Vue d'ensemble", sub: "Où en est le Togo sur l'accès universel à l'électricité en 2030, et comment évolue la forêt ?" },
  elec: { eyebrow: 'Axe 01 · Électrification', title: 'La fracture ville – campagne', sub: "Le déficit d'accès est presque entièrement rural : c'est là que se joue la cible 2030." },
  bio: { eyebrow: 'Axe 02 · Biomasse & forêts', title: 'Bois-énergie et forêts', sub: "La plupart des ménages cuisinent au bois ou au charbon, et le couvert forestier a reculé depuis 1990." },
  carbone: { eyebrow: 'Axe 03 · Bilan carbone', title: 'D’où viennent les émissions du Togo', sub: "Agriculture, forêts et terres dominent le bilan ; la production d'électricité pèse peu, mais elle augmente." },
  climat: { eyebrow: 'Axe 04 · Climatologie', title: `${K.T3.valeur} stations, ${K.T3.annee}`, sub: "Série courte : on lit des écarts entre stations, pas une tendance climatique." },
  carto: { eyebrow: 'Axe 05 · Cartographie & action', title: 'Où investir en premier', sub: `${K.Z1.valeur} forêts classées et zones protégées, du grand massif au bosquet péri-urbain.` },
  reco: { eyebrow: 'Décision · Recommandations', title: 'Simulateur et recommandations', sub: "Tester une cible d'accès, puis les décisions et leurs preuves." },
  methode: { eyebrow: 'Annexe', title: 'Méthode et données', sub: 'Indicateurs, sources, limites et téléchargements.' },
};

/* ---------- fabrique de contrôles ---------- */
function grp(label, node) {
  const g = document.createElement('div'); g.className = 'fgroup';
  const l = document.createElement('div'); l.className = 'flabel'; l.textContent = label;
  g.append(l, node); return g;
}
function mkSelect(label, opts, val, on) {
  const s = document.createElement('select'); s.className = 'fs';
  s.setAttribute('aria-label', label);
  opts.forEach(o => { const e = document.createElement('option'); e.value = o.v; e.textContent = o.l; if (String(o.v) === String(val)) e.selected = true; s.appendChild(e); });
  s.addEventListener('change', () => on(s.value));
  return grp(label, s);
}
function mkChips(label, opts, val, on) {
  const d = document.createElement('div'); d.className = 'chips'; d.setAttribute('role', 'group'); d.setAttribute('aria-label', label);
  opts.forEach(o => {
    const b = document.createElement('button'); b.type = 'button'; b.className = 'chip'; b.textContent = o.l;
    b.setAttribute('aria-pressed', String(o.v) === String(val));
    b.addEventListener('click', () => on(o.v)); d.appendChild(b);
  });
  return grp(label, d);
}
function mkSwitch(label, val, on) {
  const b = document.createElement('button'); b.type = 'button'; b.className = 'switch';
  b.setAttribute('aria-pressed', String(!!val));
  b.innerHTML = '<span class="track"><span class="knob"></span></span><span></span>';
  b.lastChild.textContent = label;
  b.addEventListener('click', () => on(!val));
  const g = document.createElement('div'); g.className = 'fgroup';
  const l = document.createElement('div'); l.className = 'flabel'; l.textContent = 'Option';
  g.append(l, b); return g;
}
function fillFilters(nodes, meta) {
  const bar = $('filterbar'); bar.innerHTML = '';
  // ni contrôle ni mention : la barre disparaît au lieu de laisser un bandeau vide
  bar.hidden = !nodes.length && !meta;
  if (bar.hidden) return;
  nodes.forEach(n => bar.appendChild(n));
  const sp = document.createElement('div'); sp.className = 'fspacer'; bar.appendChild(sp);
  const m = document.createElement('div'); m.className = 'fmeta'; m.innerHTML = meta; bar.appendChild(m);
}

/* Le pied de carte dit ce qu'il faut retenir de la figure telle qu'elle est
   filtrée à cet instant. La référence de source vit dans la bulle « ? ». */
const dire = (id, phrase) => { const e = $(id); if (e) e.innerHTML = phrase; };

/* Pagineur : il rend la tranche visible et son contrôle. `onPage` renvoie la
   nouvelle page à l'appelant, qui se redessine — l'état de page vit dans S,
   jamais dans le DOM. */
const PAR_PAGE = 10;
function pagineur(total, page, onPage) {
  const pages = Math.max(1, Math.ceil(total / PAR_PAGE));
  const p = Math.min(Math.max(0, page), pages - 1);
  const debut = p * PAR_PAGE, fin = Math.min(total, debut + PAR_PAGE);
  const fleche = (d) => `<path d="M${d > 0 ? '4.5 2.5 8 6.5 4.5 10.5' : '7.5 2.5 4 6.5 7.5 10.5'}"
    fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>`;
  const html = pages < 2 ? '' : `<div class="pager">
      <span>${debut + 1}–${fin} sur ${total}</span>
      <button type="button" data-pg="${p - 1}" ${p === 0 ? 'disabled' : ''} aria-label="Page précédente">
        <svg width="13" height="13" viewBox="0 0 13 13" aria-hidden="true">${fleche(-1)}</svg></button>
      <button type="button" data-pg="${p + 1}" ${p >= pages - 1 ? 'disabled' : ''} aria-label="Page suivante">
        <svg width="13" height="13" viewBox="0 0 13 13" aria-hidden="true">${fleche(1)}</svg></button>
    </div>`;
  return { debut, fin, page: p, html,
           brancher: hote => hote.querySelectorAll('.pager button').forEach(b =>
             b.addEventListener('click', () => onPage(+b.dataset.pg))) };
}

/* ---------- KPI : valeur à jour et limites ----------
   La mise à jour s'affiche à côté de la valeur du défi ; elle n'entre dans
   aucun calcul avec elle. */
const signe = (v, d = 1) => (v >= 0 ? '+' : '−') + nf(Math.abs(v), d);
const majTexte = (annee, texte) => `Mise à jour ${annee} : ${texte}`;
const bulle = ids => {
  const l = ids.filter(i => K[i].limite).map(i => `<b>Limite · ${K[i].nom}</b>${K[i].limite}`).join('');
  return l;
};
/* Ligne sous une carte d'indicateur : bulle des limites et valeur à jour. */
function fiche(idValeur, ids, maj = '') {
  const carte = $(idValeur).closest('.kpi');
  let pied = carte.querySelector('.kpi-maj');
  if (!pied) { pied = document.createElement('div'); pied.className = 'kpi-maj'; carte.appendChild(pied); }
  const l = bulle(ids);
  pied.innerHTML = (l ? '<button class="aide" type="button" aria-label="Limites de cet indicateur">?'
    + `<span class="aide-bulle" role="tooltip">${l}</span></button>` : '') + maj;
}
/* Forêt : à dire à côté du recul (F3). */
function repriseForet() {
  const m = K.F1.mise_a_jour, s = m.serie, creux = s.y[s.v.indexOf(Math.min(...s.v))];
  return `Série à jour : la forêt remonte depuis ${creux}, ${nf(m.valeur, 0)} km² en ${m.annee}.`;
}
/* Les limites des KPI rejoignent la bulle « ? » de la figure qui les montre. */
Object.entries({
  'ch-hero': ['E3'], 'ch-traj': ['E1'], 'ch-forest-mini': ['F4'], 'ch-map-ov': ['Z7'],
  'ch-gaz-ov': ['G1'], 'ch-gap': ['E2'], 'ch-elec': ['E1'], 'tbl-rythme': ['E5', 'E6'],
  'ch-coupures': ['E8'], 'ch-voisins': ['E9'], 'ch-rythme': ['E5'], 'ch-bio': ['C5'],
  'ch-forest': ['F3'], 'ch-forestloss': ['F3'], 'ch-combustibles': ['C3'], 'ch-sect': ['G1'],
  'ch-co2': ['G3'], 'ch-voisins-co2': ['G5'], 'ch-inventaires': ['G6'], 'ch-heat': ['T3'],
  'ch-gradient': ['T2'], 'ch-solaire': ['T6'], 'ch-fraicheur': ['T5'], 'ch-region': ['Z2'],
  'tbl-top10': ['Z7'], 'ch-chrono': ['Z5'], 'sim-res': ['E5'], 'ch-reco': ['E6']
}).forEach(([hote, ids]) => {
  const b = $(hote).closest('.panel, .hero').querySelector('.aide-bulle');
  if (b) b.insertAdjacentHTML('beforeend', bulle(ids));
});

/* ============================================================
   VUE D'ENSEMBLE
   ============================================================ */

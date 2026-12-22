/* Atlas · Navigation, cartes, thème, rail, accessibilité ; chargé en dernier. */
/* ============================================================
   NAVIGATION
   ============================================================ */
const RENDER = { overview: renderOverview, elec: renderElec, bio: renderBio,
                 carbone: renderCarbone, climat: renderClimat, carto: renderCarto,
                 reco: renderReco, methode: renderMethode };
function goto(page) {
  // changer de page en laissant une carte dépliée laisserait le voile en place
  document.querySelectorAll('.panel.agrandi').forEach(replier);
  voileAttente(true);
  // filet de sécurité : une figure qui n'arrive jamais ne doit pas bloquer la
  // page derrière un voile perpétuel
  clearTimeout(_finAttente);
  _finAttente = setTimeout(() => voileAttente(false), 9000);
  document.querySelectorAll('.page').forEach(p => p.classList.toggle('is-active', p.id === 'page-' + page));
  document.querySelectorAll('.nav-item').forEach(b => {
    if (b.dataset.page === page) {
      b.setAttribute('aria-current', 'page');
      b.scrollIntoView({ block: 'nearest', inline: 'center' });   // menu horizontal sur mobile
    } else b.removeAttribute('aria-current');
  });
  const m = PAGES[page];
  $('pg-eyebrow').textContent = m.eyebrow; $('pg-title').textContent = m.title; $('pg-sub').textContent = m.sub;
  RENDER[page]();
  if (!_enVol && page !== 'reco') voileAttente(false);   // page sans figure : rien à attendre
  window.scrollTo({ top: 0, behavior: 'instant' });
}
document.querySelectorAll('.nav-item').forEach(b => b.addEventListener('click', () => goto(b.dataset.page)));
/* Les renvois « Voir plus » de la Vue d'ensemble mènent à l'axe que la carte
   résume. Ils passent par `goto`, donc par le même chemin que la barre
   latérale : un seul endroit décide de ce qu'est changer de page. */
document.querySelectorAll('.voir-plus').forEach(b =>
  b.addEventListener('click', () => goto(b.dataset.vers)));
/* ---------- badge de méthode ----------
   Il bat jusqu'à ce que le lecteur l'ouvre, puis se tait. La marque est gardée
   pour la session : rebattre à chaque retour sur la page serait du harcèlement. */
document.querySelectorAll('.badge-methode').forEach(badge => {
  const taire = () => badge.classList.add('vu');
  badge.addEventListener('mouseenter', taire);
  badge.addEventListener('focus', taire);
  badge.addEventListener('click', taire);
});

/* ---------- agrandissement d'une carte ----------
   Le bouton est posé par le script et non dans le gabarit : vingt cartes le
   portent, l'écrire vingt fois dans le balisage n'ajouterait rien qu'un risque
   d'oubli. Seules les cartes qui montrent une figure ou un tableau en reçoivent
   un — agrandir un indicateur-clé n'a pas de sens. */
const ICONE_AGRANDIR =
  '<svg width="14" height="14" viewBox="0 0 14 14" fill="none" stroke="currentColor"'
  + ' stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
  + '<path d="M5.4 1.6H1.6v3.8M8.6 1.6h3.8v3.8M12.4 8.6v3.8H8.6M1.6 8.6v3.8h3.8"/></svg>';
const ICONE_REDUIRE =
  '<svg width="14" height="14" viewBox="0 0 14 14" fill="none" stroke="currentColor"'
  + ' stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
  + '<path d="M1.6 5.4h3.8V1.6M12.4 5.4H8.6V1.6M8.6 8.6h3.8v3.8M5.4 8.6H1.6v3.8"/></svg>';

const voile = document.createElement('div');
voile.className = 'voile';
voile.hidden = true;
document.body.appendChild(voile);

function replier(panneau) {
  panneau.classList.remove('agrandi');
  const bouton = panneau.querySelector('.agrandir');
  bouton.innerHTML = ICONE_AGRANDIR;
  bouton.title = 'Agrandir';
  bouton.setAttribute('aria-label', 'Agrandir la carte');
  voile.hidden = true;
  document.body.classList.remove('fige');
  redimensionner(panneau);
}

function deplier(panneau) {
  document.querySelectorAll('.panel.agrandi').forEach(replier);
  panneau.classList.add('agrandi');
  const bouton = panneau.querySelector('.agrandir');
  bouton.innerHTML = ICONE_REDUIRE;
  bouton.title = 'Réduire';
  bouton.setAttribute('aria-label', 'Réduire la carte');
  voile.hidden = false;
  document.body.classList.add('fige');
  redimensionner(panneau);
}

/* Plotly dimensionne au moment du tracé : sans ce rappel, la figure garderait
   la taille qu'elle avait avant le dépliage. */
function redimensionner(panneau) {
  requestAnimationFrame(() => {
    panneau.querySelectorAll('.js-plotly-plot').forEach(gd => {
      try { Plotly.Plots.resize(gd); } catch (e) { /* figure pas encore tracée */ }
    });
  });
}

function poserBoutonsAgrandir() {
  document.querySelectorAll('.panel').forEach(panneau => {
    if (panneau.querySelector('.agrandir')) return;
    if (!panneau.querySelector('.chart, .tblwrap, .signals')) return;
    const bouton = document.createElement('button');
    bouton.type = 'button';
    bouton.className = 'agrandir';
    bouton.innerHTML = ICONE_AGRANDIR;
    bouton.title = 'Agrandir';
    bouton.setAttribute('aria-label', 'Agrandir la carte');
    bouton.addEventListener('click', () =>
      panneau.classList.contains('agrandi') ? replier(panneau) : deplier(panneau));
    panneau.appendChild(bouton);
  });
}

voile.addEventListener('click', () =>
  document.querySelectorAll('.panel.agrandi').forEach(replier));
addEventListener('keydown', e => {
  if (e.key === 'Escape') document.querySelectorAll('.panel.agrandi').forEach(replier);
});
poserBoutonsAgrandir();

/* ---------- thème ----------
   Le choix est mémorisé et rejoué avant le premier rendu par le script du
   gabarit. Ici, on gère le basculement : les figures sont peintes par le
   serveur, qui reçoit le thème en paramètre — les redemander est la seule
   façon de faire suivre la palette sans recharger la page. */
const CLE_THEME = 'atlas-togo:theme';
const themeMemorise = () => {
  try { return localStorage.getItem(CLE_THEME); } catch (e) { return null; }
};
const modeSombre = () => {
  const choisi = document.documentElement.getAttribute('data-theme');
  return choisi ? choisi === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
};
function refletTheme() {
  const sombre = modeSombre();
  document.documentElement.classList.toggle('is-dark', sombre);
  // le fond posé en ligne par le gabarit doit suivre, sinon il fige la teinte
  document.documentElement.style.background = sombre ? '#0D1012' : '#F6F8F7';
  $('theme-label').textContent = sombre ? 'Mode clair' : 'Mode sombre';
  $('theme-toggle').title = sombre ? 'Passer en mode clair' : 'Passer en mode sombre';
}
function redessinerPage() {
  const actif = document.querySelector('.page.is-active');
  if (actif && typeof RENDER === 'object') RENDER[actif.id.replace('page-', '')]();
}
function appliquerTheme(choix) {
  if (choix) document.documentElement.setAttribute('data-theme', choix);
  else document.documentElement.removeAttribute('data-theme');
  refletTheme();
  redessinerPage();
}
$('theme-toggle').addEventListener('click', () => {
  const choix = modeSombre() ? 'light' : 'dark';
  try { localStorage.setItem(CLE_THEME, choix); } catch (e) { /* stockage indisponible */ }
  appliquerTheme(choix);
});
// sans choix mémorisé, le thème suit le réglage du système, changements compris
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => {
  if (!themeMemorise()) appliquerTheme(null);
});
refletTheme();

/* ---------- rail repliable ---------- */
const CLE_RAIL = 'atlas-togo:rail-replie';
const app = document.querySelector('.app');
function refletRail(replie) {
  app.classList.toggle('is-folded', replie);
  const b = $('rail-toggle');
  b.setAttribute('aria-expanded', String(!replie));
  b.title = replie ? 'Déplier le menu' : 'Replier le menu';
  // en mode replié, seul l'indice reste : l'intitulé passe en infobulle
  document.querySelectorAll('.nav-item').forEach(n => {
    n.title = replie ? n.querySelector('.lbl').textContent : '';
  });
  const actif = document.querySelector('.page.is-active');
  if (actif && typeof RENDER === 'object') RENDER[actif.id.replace('page-', '')]();
}
$('rail-toggle').addEventListener('click', () => {
  const replie = !app.classList.contains('is-folded');
  refletRail(replie);
  try { localStorage.setItem(CLE_RAIL, replie ? '1' : '0'); } catch (e) { /* stockage indisponible */ }
});
try { if (localStorage.getItem(CLE_RAIL) === '1') refletRail(true); } catch (e) { /* idem */ }
let rt; addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => { const a = document.querySelector('.page.is-active'); if (a) RENDER[a.id.replace('page-', '')](); }, 200); });
goto('overview');

/* ---------- accessibilité ---------- */
document.querySelectorAll('.aide').forEach((b, i) => {
  const bulleAide = b.querySelector('.aide-bulle');
  if (bulleAide) { bulleAide.id ||= 'aide-' + i; b.setAttribute('aria-describedby', bulleAide.id); }
});
addEventListener('keydown', e => {
  if (e.key === 'Escape' && document.activeElement.matches('.aide')) document.activeElement.blur();
});
/* Un filtre redessine sa barre : on rend le focus au contrôle équivalent. */
let _vise = null;
const CONTROLES = 'button, select';
['click', 'change'].forEach(type => {
  document.addEventListener(type, e => {
    const c = e.target.closest?.(CONTROLES), zone = c?.parentElement.closest('[id]');
    _vise = zone ? { c, id: zone.id, rang: [...zone.querySelectorAll(CONTROLES)].indexOf(c) } : null;
  }, true);
  document.addEventListener(type, () => {
    if (_vise && !_vise.c.isConnected) $(_vise.id)?.querySelectorAll(CONTROLES)[_vise.rang]?.focus({ preventScroll: true });
  });
});

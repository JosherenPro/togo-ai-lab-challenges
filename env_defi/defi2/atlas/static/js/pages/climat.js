/* Atlas · Page Climat. */
/* ---------- rampe divergente de la matrice climatique ----------
   Sept crans, le median neutre : `divStep` situe un ecart signe sur la rampe,
   `t` etant le seuil unitaire au-dela duquel l'ecart cesse d'etre du bruit. */
const DIV_STEPS = ['--dc3', '--dc2', '--dc1', '--d0', '--dw1', '--dw2', '--dw3'];
function divStep(v, t) {
  if (v <= -t * 2) return 0; if (v <= -t) return 1; if (v < -t / 3) return 2;
  if (v <= t / 3) return 3; if (v < t) return 4; if (v < t * 2) return 5; return 6;
}

/* ============================================================
   04 CLIMATOLOGIE
   ============================================================ */
/* ---------- climatologie ---------- */
//: rattachement des stations aux régions — il ne vient pas de la source mais du
//: découpage administratif, et sert à lire la matrice du nord au sud
const REGION_STATION = {
  'Dapaong': 'Savanes', 'Mango': 'Savanes', 'Kara': 'Kara', 'Niamtougou': 'Kara',
  'Sokodé': 'Centrale', 'Sotouboua': 'Centrale', 'Atakpamé': 'Plateaux',
  'Kouma konda': 'Plateaux', 'Lomé': 'Maritime', 'Tabligbo': 'Maritime'
};
const MESURES = { max: 'Maximales', min: 'Minimales' };

/* Le fichier des températures ne donne que le nom des villes. Les coordonnées
   ci-dessous viennent du répertoire officiel des localités ; deux d'entre elles
   se recoupent avec les polygones fournis (Sotouboua, Kouma Konda), ce qui les
   valide. Elles servent uniquement à rattacher un site forestier à la station
   la plus proche. */
const STATION_POS = {
  'Lomé': [1.2228, 6.1319], 'Tabligbo': [1.5000, 6.5833], 'Atakpamé': [1.1333, 7.5333],
  'Kouma konda': [0.5833, 6.9500], 'Sotouboua': [0.9850, 8.5633], 'Sokodé': [1.1333, 8.9833],
  'Kara': [1.1861, 9.5511], 'Niamtougou': [1.1039, 9.7681], 'Mango': [0.4708, 10.3592],
  'Dapaong': [0.2075, 10.8625]
};
/* Station la plus proche d'un site, et sa maximale moyenne sur les sept ans. */
function stationProche(lon, lat) {
  let choisie = null, best = Infinity;
  for (const [v, [xl, yl]] of Object.entries(STATION_POS)) {
    const dx = (xl - lon) * 111.32 * Math.cos(lat * Math.PI / 180), dy = (yl - lat) * 110.57;
    const d = dx * dx + dy * dy;
    if (d < best) { best = d; choisie = v; }
  }
  const serie = DATA.temps.max[choisie];
  return { station: choisie, km: Math.sqrt(best),
           tmax: serie.reduce((a, b) => a + b, 0) / serie.length };
}

/* Les trois axes ne se rencontrent qu'à l'échelle nationale et annuelle :
   c'est la seule clé commune entre dix stations, un inventaire national et un
   taux d'accès. La fenêtre commune est celle des relevés, 2013 – 2019. */

function serieCroise(mesure) {
  const T = DATA.temps, annees = T.years.map(Number);
  const val = (serie, an) => { const i = serie.y.indexOf(an); return i < 0 ? null : serie.v[i]; };
  return annees.map((an, j) => {
    const temp = T.cities.reduce((a, v) => a + T[mesure][v][j], 0) / T.cities.length;
    const ghg = val(DATA.ghg, an), pop = val(DATA.pop, an), acc = val(DATA.elecNat, an);
    const cuis = val(DATA.cook, an);
    return { an, climat: temp,
             carbone: ghg == null || pop == null ? null : ghg * 1e6 / pop,
             elec: acc,
             biomasse: cuis == null ? null : 100 - cuis };
  }).filter(p => p.climat != null && p.carbone != null && p.elec != null
                 && p.biomasse != null);
}

function statsClimat(mesure) {
  const T = DATA.temps, villes = T.cities, annees = T.years.map(Number);
  const valeurs = villes.map(v => T[mesure][v]);
  // référence par année : la moyenne des stations de cette année-là, de sorte
  // qu'une colonne se lise comme le profil du pays cette année-là
  const refs = annees.map((_, j) => valeurs.reduce((a, l) => a + l[j], 0) / villes.length);
  const seuils = annees.map((_, j) => {
    const m = refs[j];
    const ec = Math.sqrt(valeurs.reduce((a, l) => a + (l[j] - m) ** 2, 0) / villes.length);
    return Math.max(0.2, ec / 2);
  });
  const lignes = villes.map((v, i) => {
    const serie = valeurs[i];
    // écart moyen entre la maximale et la minimale du jour : il ne dépend pas
    // de la mesure affichée, c'est une signature de la station
    const amp = annees.map((_, j) => T.max[v][j] - T.min[v][j]);
    return {
      station: v, region: REGION_STATION[v] || '—', serie,
      amplitude: amp.reduce((x, y) => x + y, 0) / amp.length,
      moyenne: serie.reduce((a, b) => a + b, 0) / serie.length,
      pente: (serie[serie.length - 1] - serie[0]) / (serie.length - 1),
      variation: serie[serie.length - 1] - serie[0]
    };
  });
  return { annees, refs, seuils, lignes };
}

function renderClimat() {
  fillFilters([], '');   // page sans barre de filtres : tout vit dans les cartes
  const T = DATA.temps, mesure = S.climat.mesure;
  const st = statsClimat(mesure);

  // --- contrôle Maximales / Minimales, dans la carte de la matrice
  $('sel-mesure').innerHTML = '<span class="seg" role="group" aria-label="Indicateur">'
    + Object.entries(MESURES).map(([cle, lib]) =>
        `<button type="button" data-mes="${cle}" aria-pressed="${cle === mesure}">${lib}</button>`
      ).join('') + '</span>';
  $('sel-mesure').querySelectorAll('button').forEach(b =>
    b.addEventListener('click', () => { S.climat.mesure = b.dataset.mes; renderClimat(); }));

  // --- contrôle Station, dans la carte du profil
  const sel = $('sel-station');
  sel.innerHTML = T.cities.map(v =>
    `<option value="${v}"${v === S.climat.station ? ' selected' : ''}>${v}</option>`).join('');
  sel.onchange = () => { S.climat.station = sel.value; renderClimat(); };

  // --- les quatre indicateurs-clés suivent la mesure
  const tri = [...st.lignes].sort((a, b) => b.variation - a.variation);
  const chaud = [...st.lignes].sort((a, b) => b.moyenne - a.moyenne)[0];
  const frais = [...st.lignes].sort((a, b) => a.moyenne - b.moyenne)[0];
  const vedette = mesure === 'max' ? chaud : frais;
  const hausse = st.lignes.filter(l => l.variation > 0).length;
  const moyEcart = st.lignes.reduce((a, l) => a + l.variation, 0) / st.lignes.length;
  const a0 = st.annees[0], a1 = st.annees[st.annees.length - 1];
  const pose = (cle, lib, val, unite, coul, mention) => {
    $('lb-' + cle).textContent = lib;
    $('k-' + cle).innerHTML = val + (unite ? `<span class="kpi-unit">${unite}</span>` : '');
    $('m-' + cle).innerHTML = `<span class="dot" style="background:var(${coul})"></span>${mention}`;
  };
  pose('ecart', `Écart moyen ${a1} vs ${a0}`,
       (moyEcart >= 0 ? '+' : '−') + nf(Math.abs(moyEcart), 2), '°C', '--warn',
       `${st.lignes.length} stations · série de ${a1 - a0 + 1} ans`);
  pose('extreme', mesure === 'max' ? 'Station la plus chaude' : 'Station la plus fraîche',
       `<span style="font-size:26px">${vedette.station}</span>`, '',
       mesure === 'max' ? '--crit' : '--warn',
       `${nf(vedette.moyenne, 1)} °C de moyenne`);
  pose('hausse', 'Hausse la plus forte',
       (tri[0].variation >= 0 ? '+' : '−') + nf(Math.abs(tri[0].variation), 2), '°C', '--crit',
       `${tri[0].station} · ${tri[0].region}`);
  pose('nb', 'Stations en hausse', hausse, `/ ${st.lignes.length}`, '--warn',
       `${st.lignes.length - hausse} en baisse apparente`);

  dire('say-heat', `Chaque année, les deux stations extrêmes sont les mêmes :`
    + (mesure === 'max'
        ? ` ${chaud.station} garde les après-midis les plus chauds, ${frais.station} les plus doux.`
        : ` ${chaud.station} garde les nuits les plus douces, ${frais.station} les plus fraîches.`)
    + ` Latitude et altitude peuvent l'expliquer.`);

  // --- la matrice : la case écrit la température, la couleur porte l'écart à
  //     la moyenne des stations de l'année
  const ordre = [...st.lignes].sort((a, b) => b.variation - a.variation);
  const maxAmp = Math.max(...st.lignes.map(l => l.amplitude));
  const enTetes = ['<th style="text-align:left;padding:0 10px 8px 0">Station</th>',
                   '<th style="text-align:right;padding:0 14px 8px 0">Amplitude</th>']
    .concat(st.annees.map(a => `<th style="text-align:center;padding:0 3px 8px">${a}</th>`))
    .concat([`<th style="text-align:center;padding:0 10px 8px">Évolution · moyenne/an</th>`,
             `<th style="text-align:right;padding:0 0 8px 12px">Variation ${a0} → ${a1}</th>`]);
  const corps = ordre.map(l => {
    const cases = l.serie.map((v, j) => {
      const ecart = v - st.refs[j];
      const pas = divStep(ecart, st.seuils[j]);
      const encre = (pas === 0 || pas === 6) ? 'var(--paper)' : 'var(--ink)';
      return `<td style="padding:3px 2px;text-align:center"
        title="${l.station} · ${st.annees[j]} : ${nf(v, 2)} °C (${ecart >= 0 ? '+' : '−'}${nf(Math.abs(ecart), 2)} °C vs la moyenne des stations)">
        <div style="background:var(${DIV_STEPS[pas]});border-radius:2px;padding:6px 0;
             font-family:var(--f-mono);font-size:11px;color:${encre}${pas === 3 ? ';opacity:.75' : ''}">
          ${nf(v, 1)}</div></td>`;
    }).join('');
    const teinte = l.pente > 0.005 ? 'var(--dw2)' : l.pente < -0.005 ? 'var(--dc2)' : 'var(--ink-3)';
    const fleche = l.variation > 0.005 ? '▲' : l.variation < -0.005 ? '▼' : '■';
    const active = l.station === S.climat.station;
    return `<tr${active ? ' class="ligne-choisie"' : ''}><td style="white-space:nowrap;padding-right:10px">
        <span style="color:var(--ink);font-weight:600">${l.station}</span>
        <span style="font-family:var(--f-mono);font-size:11px;color:var(--ink-3);display:block">${l.region}</span></td>
      <td style="padding:3px 14px 3px 0;text-align:right;white-space:nowrap"
          title="${l.station} : ${nf(l.amplitude, 1)} °C d'écart moyen entre la maximale et la minimale du jour">
        <span style="display:inline-flex;align-items:center;gap:7px">
          <span style="display:inline-block;width:36px;height:5px;border-radius:3px;background:var(--line-2)">
            <span style="display:block;height:100%;border-radius:3px;background:var(--ink-2);
                  width:${(l.amplitude / maxAmp * 100).toFixed(1)}%"></span></span>
          <span style="font-family:var(--f-mono);font-size:11.5px;color:var(--ink)">${nf(l.amplitude, 1)}</span></span></td>
      ${cases}
      <td style="text-align:center;padding:3px 10px">
        <div style="display:flex;flex-direction:column;align-items:center;gap:1px">
          ${sparkSvg(l.serie, teinte)}
          <span style="font-family:var(--f-mono);font-size:11px;color:${teinte}">
            ${l.pente >= 0 ? '+' : '−'}${nf(Math.abs(l.pente), 2)} °C/an</span></div></td>
      <td style="text-align:right;white-space:nowrap;padding-left:12px">
        <span style="color:${teinte};font-size:10px;margin-right:6px">${fleche}</span>
        <span style="font-family:var(--f-mono);font-size:12.5px;color:var(--ink)">
          ${l.variation >= 0 ? '+' : '−'}${nf(Math.abs(l.variation), 2)} °C</span></td></tr>`;
  }).join('');
  const paliers = DIV_STEPS.map(c =>
    `<span style="width:30px;height:11px;border-radius:1px;background:var(${c})"></span>`).join('');
  $('ch-heat').innerHTML =
    `<table class="tbl tbl-compact" style="font-size:13px"><thead><tr>${enTetes.join('')}</tr></thead>
     <tbody>${corps}</tbody></table>
     <div style="display:flex;align-items:center;gap:8px;margin-top:16px;flex-wrap:wrap">
       <span style="font-family:var(--f-mono);font-size:11px;color:var(--ink-3)">plus frais</span>
       ${paliers}
       <span style="font-family:var(--f-mono);font-size:11px;color:var(--ink-3)">plus chaud</span>
       <span style="font-size:12px;color:var(--ink-3);margin-left:14px">
         écart à la moyenne des stations de la même année · <b>amplitude</b> : écart moyen
         entre la maximale et la minimale du jour, il ne change pas avec le
         bouton Maximales / Minimales</span></div>`;

  // --- profil mensuel : minimales et maximales sur un seul axe
  const station = S.climat.station;
  const mois = ['J', 'F', 'M', 'A', 'M', 'J', 'J', 'A', 'S', 'O', 'N', 'D'];
  const hautes = T.monthly.max[station], basses = T.monthly.min[station];
  const amplitude = hautes.map((v, i) => v - basses[i]);
  const iAmp = amplitude.indexOf(Math.max(...amplitude));
  const moisNom = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet',
                   'août', 'septembre', 'octobre', 'novembre', 'décembre'];
  dire('say-mois', `À ${station}, l'écart du jour à la nuit culmine à <b>${nf(amplitude[iAmp], 1)} °C</b>`
    + ` en ${moisNom[iAmp]} : c'est lui, autant que la chaleur, qui décide du confort réel.`);
  tracer('ch-month', { station: S.climat.station, h: 200 });

  // --- évolution au fil des années, au pas mensuel : la donnée telle qu'elle a
  //     été relevée, saisonnalité comprise
  // une seule série porte une teinte : les neuf autres sont du contexte, pas
  // des catégories. Elles n'entrent ni en légende ni en étiquette.
  tracer('ch-delta', { station: S.climat.station, mesure: S.climat.mesure, h: 170 });

  renderCroise(mesure);

  fiche('k-ecart', ['T3']); fiche('k-extreme', ['T2']); fiche('k-hausse', ['T3']); fiche('k-nb', ['T3']);
  tracer('ch-gradient', { h: 300 });
  dire('say-ch-gradient', `Écart moyen de maximale entre Dapaong et Lomé : ${signe(K.T2.valeur)} °C (${K.T2.annee}).`);
  tracer('ch-solaire', { h: 300 });
  dire('say-ch-solaire', `${K.T6.detail.station} : <b>${nf(K.T6.valeur, 2)} ${K.T6.unite}</b> (${K.T6.annee}).`);
  $('in-seuil').onchange = $('in-base').onchange = renderFraicheur;
  renderFraicheur();
}

let _fraicheur = 0;
async function renderFraicheur() {
  const q = { seuil: $('in-seuil').value, base: $('in-base').value }, tour = ++_fraicheur;
  let r, corps;
  try {
    r = await fetch('api/fraicheur?' + new URLSearchParams(q));
    corps = await r.json();
  } catch (e) { r = { ok: false }; corps = { erreur: 'Calcul indisponible : vérifiez la connexion.' }; }
  if (tour !== _fraicheur) return;       // un réglage plus récent a été demandé
  if (!r.ok) {
    $('say-ch-fraicheur').textContent = corps.erreur || 'Seuils invalides.';
    return;
  }
  const par = Object.entries(corps).sort((a, b) => b[1].degres_jours - a[1].degres_jours);
  dire('say-ch-fraicheur', `Besoin le plus fort à <b>${par[0][0]}</b> : ${nf(par[0][1].degres_jours, 0)} degrés-jours par an.`);
  tracer('ch-fraicheur', { ...q, h: 340 });
}

/* ---------- croisement des trois axes ---------- */
function renderCroise(mesure) {
  const pts = serieCroise(mesure);
  tracer('ch-croise', { mesure: S.climat.mesure, h: 250 });

  // --- le commentaire résume les quatre grandeurs à la fois : la figure les
  //     montre ensemble, la phrase doit les lire ensemble
  const debut = pts[0], fin = pts[pts.length - 1];
  const ecart = cle => (fin[cle] / debut[cle] - 1) * 100;
  const amplitudeClimat = Math.abs(
    (Math.max(...pts.map(p => p.climat)) - Math.min(...pts.map(p => p.climat)))
    / debut.climat * 100);

  dire('say-croise',
    `De ${debut.an} à ${fin.an}, l'accès à l'électricité gagne`
    + ` <b>${nf(Math.abs(ecart('elec')), 0)} %</b> de son niveau de départ,`
    + ` la part sans cuisson propre en perd ${nf(Math.abs(ecart('biomasse')), 0)} %`
    + ` et les émissions par habitant ${ecart('carbone') >= 0 ? 'en gagnent' : 'en perdent'}`
    + ` ${nf(Math.abs(ecart('carbone')), 0)} %.`
    + ` La température, elle, ne s'écarte jamais de plus de`
    + ` <b>${nf(amplitudeClimat, 1)} %</b> : son aire reste un fil quand les autres enflent.`
    + ` Sept ans suffisent à voir bouger une politique, pas un climat.`);
}

//: courbe d'évolution en SVG, cadrée sur sa propre amplitude : on y lit une
//: forme de parcours, jamais un niveau comparable d'une ligne à l'autre
function sparkSvg(valeurs, couleur, largeur = 96, hauteur = 17) {
  const bas = Math.min(...valeurs), haut = Math.max(...valeurs);
  const etendue = (haut - bas) || 1, marge = 4;
  const pas = (largeur - 2 * marge) / (valeurs.length - 1);
  const pts = valeurs.map((v, i) => [marge + i * pas,
    hauteur - marge - (v - bas) / etendue * (hauteur - 2 * marge)]);
  const trace = pts.map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(' ');
  const [fx, fy] = pts[pts.length - 1];
  return `<svg width="${largeur}" height="${hauteur}" viewBox="0 0 ${largeur} ${hauteur}"
    style="display:block" aria-hidden="true">
    <polyline points="${trace}" fill="none" stroke="${couleur}" stroke-width="1.5"
      stroke-linejoin="round" stroke-linecap="round"/>
    <circle cx="${fx.toFixed(1)}" cy="${fy.toFixed(1)}" r="2.6" fill="${couleur}"
      stroke="var(--surface)" stroke-width="1.5"/></svg>`;
}

/* ============================================================
   05 CARTOGRAPHIE & ACTION
   ============================================================ */

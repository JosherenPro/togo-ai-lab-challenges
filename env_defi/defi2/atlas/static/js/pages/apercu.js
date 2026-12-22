/* Atlas · Page Vue d'ensemble. */
/* Carte ou tableau : deux lectures du même classement de priorité. La carte
   dit où, le tableau dit combien — l'une ne remplace pas l'autre. */
function renderPrioOverview() {
  const sites = scored();
  const carte = S.overview.vue === 'carte';

  $('sel-vue-ov').innerHTML = '<span class="seg" role="group" aria-label="Affichage">'
    + [['carte', 'Carte'], ['tableau', 'Tableau']].map(([v, l]) =>
        `<button type="button" data-vue="${v}" aria-pressed="${v === S.overview.vue}">${l}</button>`
      ).join('') + '</span>';
  $('sel-vue-ov').querySelectorAll('button').forEach(b =>
    b.addEventListener('click', () => { S.overview.vue = b.dataset.vue; renderPrioOverview(); }));

  $('ch-map-ov').hidden = !carte;
  $('tbl-prio-ov').hidden = carte;

  // le classement complet, pas seulement sa tête : la pagination le rend
  // parcourable sans allonger la carte
  const classes = [...sites].filter(z => z.km2 >= 1).sort((a, b) => b.score - a.score);
  const top = classes.slice(0, 10);
  const pg = pagineur(classes.length, S.overview.page,
                      p => { S.overview.page = p; renderPrioOverview(); });
  S.overview.page = pg.page;
  if (carte) {
    tracer('ch-map-ov', { h: 470, stations: false });
  } else {
    // colonne étroite : préfecture sous le nom, le statut de classement reste sur sa page
    $('tbl-prio-ov').innerHTML = `<table class="tbl tbl-compact"><thead><tr>
      <th>#</th><th>Site</th><th class="n">km²</th><th style="min-width:92px">Priorité</th></tr></thead><tbody>`
      + classes.slice(pg.debut, pg.fin).map((z, i) => `<tr>
        <td class="n" style="width:22px">${pg.debut + i + 1}</td>
        <td><span class="strong">${z.nom.replace(/^Forêt classée (de |des |d')?/, '')}</span>
          <div style="color:var(--ink-3);font-size:11px">${z.pref}</div></td>
        <td class="n">${nf(z.km2, 1)}</td>
        <td><div style="display:flex;align-items:center;gap:8px">
          <span class="minibar-track" style="flex:1;min-width:36px"><span class="minibar" style="width:${z.score}%"></span></span>
          <span class="n" style="min-width:34px;text-align:right">${nf(z.score, 1)}</span></div></td></tr>`).join('')
      + '</tbody></table>' + pg.html;
    pg.brancher($('tbl-prio-ov'));
  }
  const cumul = top.reduce((a, z) => a + z.km2, 0);
  const total = sites.reduce((a, z) => a + z.km2, 0);
  dire('say-prio-ov', `Les dix sites à protéger en premier couvrent <b>${nf(cumul, 0)} km²</b>,`
    + ` soit ${nf(cumul / total * 100, 0)} % de la surface de tous les sites cartographiés.`);
}

function renderOverview() {
  // page sans barre de filtres : l'année de référence est celle de la dernière
  // mesure, et les deux autres contrôles n'agissaient sur rien
  fillFilters([], '');

  renderPrioOverview();

  // --- émissions par secteur, empilées par gaz
  tracer('ch-gaz-ov', { h: 250 });
  const totGaz = Object.values(GES).reduce((a, g) => a + g.Total, 0);
  const totCO2 = Object.values(GES).reduce((a, g) => a + g.CO2, 0);
  const parGaz = [['CO₂', 'CO2', '--s1'], ['CH₄', 'CH4', '--s2'], ['N₂O', 'N2O', '--s3']]
    .map(([lib, cle, c]) => ({ lib, c, v: Object.values(GES).reduce((a, g) => a + g[cle], 0) }));
  $('tbl-gaz-ov').innerHTML = '<table class="tbl tbl-compact"><tbody>'
    + parGaz.map(g => `<tr>
        <td style="width:14px"><span style="display:inline-block;width:9px;height:9px;
          border-radius:2px;background:var(${g.c})"></span></td>
        <td class="strong">${g.lib}</td>
        <td class="n">${nf(g.v, 0)} Gg</td>
        <td class="n">${nf(g.v / totGaz * 100, 1)} %</td></tr>`).join('')
    + '</tbody></table>';
  dire('say-gaz-ov', `La longueur d'une barre donne ce que rejette le secteur, les couleurs les gaz.`
    + ` Sur l'ensemble du pays, le CO₂ fait <b>${nf(totCO2 / totGaz * 100, 1)} %</b> des émissions ;`
    + ` dans l'industrie, c'est le méthane qui domine.`);

  const e1 = K.E1, e2 = K.E2, e3 = K.E3, c1 = K.C1, f1 = K.F1;
  document.querySelector('#page-overview .hero-val').innerHTML =
    nf(e3.valeur / 1e6, 2) + '<span class="u"> millions</span>';
  document.querySelector('#page-overview .hero .eyebrow').textContent =
    "Population sans accès à l'électricité · " + e3.annee;
  $('maj-hero').textContent = majTexte(e3.mise_a_jour.annee, nf(e3.mise_a_jour.valeur / 1e6, 2) + ' millions');
  const rural = K.E5.detail.milieux.rural;
  dire('say-hero', `<b>${nf(K.E4.valeur, 0)} % d'entre eux vivent à la campagne.</b> Si le rythme`
    + ` ${rural.depart}-${rural.fin} continue (${signe(rural.rythme)} point par an), seuls`
    + ` ${nf(K.E6.detail.rural, 0)} % des ruraux auront l'électricité en ${K.E6.annee}, au lieu de 100 %.`
    + ` C'est un calcul, pas une prévision.`);
  tracer('ch-hero', { h: 150 });

  const carte = (cle, valeur, unite, coul, mention) => {
    $('k-o-' + cle).innerHTML = valeur + `<span class="kpi-unit">${unite}</span>`;
    $('m-o-' + cle).innerHTML = `<span class="dot" style="background:var(${coul})"></span>${mention}`;
  };
  const nat = e1.detail.national, urb = e1.detail.urbain, rur = e1.detail.rural;
  const n1 = nat.y.length - 1, i0 = nat.y.indexOf(2010);
  carte('e1', nf(e1.valeur, 1), '%', '--good',
    `${signe((nat.v[n1] - nat.v[i0]) / (nat.y[n1] - 2010))} pts/an · 2010-${nat.y[n1]}`);
  fiche('k-o-e1', ['E1'], majTexte(e1.mise_a_jour.annee, nf(e1.mise_a_jour.valeur, 1) + ' %'));
  carte('e2', nf(e2.valeur, 1), 'pts', '--crit',
    `${nf(urb.v[urb.v.length - 1], 1)} % urbain vs ${nf(rur.v[rur.v.length - 1], 1)} % rural`);
  fiche('k-o-e2', ['E2'], majTexte(e2.mise_a_jour.annee, nf(e2.mise_a_jour.valeur, 1) + ' pts'));
  carte('c1', nf(c1.valeur, 1), '%', '--serious', `${c1.annee}`);
  fiche('k-o-c1', ['C1'], majTexte(c1.mise_a_jour.annee, nf(c1.mise_a_jour.valeur, 1) + ' %'));
  carte('f1', nf(f1.valeur, 0), 'km²', '--crit',
    `${signe(K.F2.detail.perte_pct)} % · ${K.F2.annee}`);
  fiche('k-o-f1', ['F1'], repriseForet());
  dire('say-mini', `À gauche, la surface de forêt : <b>${nf(-K.F2.valeur, 0)} km²</b> perdus depuis`
    + ` ${K.F2.annee.split('-')[0]}. ${repriseForet()} À droite, la part du bois et des déchets dans`
    + ` l'énergie consommée. Ces courbes ne prouvent pas que l'un cause l'autre.`);

  tracer('ch-gradient-ov', { h: 250 });
  dire('say-gradient-ov', `Chaque point est une station météo, du sud au nord. À Dapaong, la température`
    + ` maximale dépasse celle de Lomé de <b>${nf(K.T2.valeur, 1)} °C</b> en moyenne (${K.T2.annee}).`);

  tracer('ch-traj', { h: 225 });
  tracer('ch-forest-mini', { h: 235 });
  tracer('ch-bio-mini', { h: 235 });
}

/* ============================================================
   01 ÉLECTRIFICATION
   ============================================================ */

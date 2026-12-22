/* Atlas · Page Biomasse et forêt. */
/* ============================================================
   02 BIOMASSE & FORÊTS
   ============================================================ */
const LIB_BIO = { cuis: 'Population sans cuisson propre', renouv: 'Renouvelables',
                  foret: 'Forêt restante', perte: 'Perte de forêt' };
const BIO_DEFS = {
  biomass: { court: 'Biomasse', src: () => DATA.biomass, c: '--s2', t: 'Combustibles renouvelables et déchets' },
  cook: { court: 'Cuisson propre', src: () => DATA.cook, c: '--s1', t: 'Accès à la cuisson propre' },
  renew: { court: 'Renouvelables', src: () => DATA.renew, c: '--s3', t: "Renouvelables dans l'énergie finale" }
};
function renderBio() {
  // page sans barre de filtres : le choix d'indicateur vit dans la carte qu'il
  // pilote. Le filtre Région n'avait qu'une valeur ; la rupture de série de 1990
  // est signalée d'office, c'est une réserve de lecture, pas une option.
  fillFilters([], '');

  const choix = $('sel-bio');
  choix.innerHTML = '<span class="seg" role="group" aria-label="Indicateur affiché">'
    + Object.entries(BIO_DEFS).map(([cle, d]) =>
        `<button type="button" data-ind="${cle}" aria-pressed="${cle === S.bio.ind}">`
        + `${d.court}</button>`).join('')
    + '</span>';
  choix.querySelectorAll('button').forEach(b =>
    b.addEventListener('click', () => { S.bio.ind = b.dataset.ind; renderBio(); }));

  const def = BIO_DEFS[S.bio.ind], src = def.src();
  $('ttl-bio').textContent = def.t;
  const dernier = src.v[src.v.length - 1], anDernier = src.y[src.y.length - 1];
  const pente = (src.v[src.v.length - 1] - src.v[src.v.length - 4]) / 3;
  dire('say-bio', {
    biomass: `Part du bois, du charbon et des résidus dans toute l'énergie consommée :`
      + ` <b>${nf(dernier, 1)} %</b> en ${anDernier}, dernière année disponible.`,
    cook: `Part des habitants qui cuisinent avec un combustible propre, comme le gaz :`
      + ` <b>${nf(dernier, 1)} %</b> en ${anDernier}, soit ${nf(pente, 1)} point de plus par an.`
      + ` À ce rythme, le bois restera longtemps dans les cuisines.`,
    renew: `Part de l'énergie dite renouvelable : <b>${nf(dernier, 1)} %</b> en ${anDernier}. Ce chiffre`
      + ` élevé vient surtout du bois de feu, pas du solaire.`
  }[S.bio.ind]);

  // --- année repérée sur les courbes : les années de la série forestière
  const annees = DATA.forest.y;
  if (!annees.includes(S.bio.annee)) S.bio.annee = annees[annees.length - 1];
  const annee = S.bio.annee;
  const selAn = $('sel-annee-foret');
  selAn.innerHTML = annees.map(y =>
    `<option value="${y}"${y === annee ? ' selected' : ''}>${y}</option>`).join('');
  selAn.onchange = () => { S.bio.annee = +selAn.value; renderBio(); };

  // --- les quatre indicateurs-clés lus à l'année choisie
  const lire = (serie, y) => { const i = serie.y.indexOf(y); return i < 0 ? null : serie.v[i]; };
  const poseKpi = (cle, valeur, unite, couleur, mention) => {
    $('lb-' + cle).textContent = LIB_BIO[cle] + ' · ' + annee;
    $('k-' + cle).innerHTML = (valeur === null ? '—' : valeur)
      + (valeur === null ? '' : `<span class="kpi-unit">${unite}</span>`);
    $('m-' + cle).innerHTML = `<span class="dot" style="background:var(${couleur})"></span>${mention}`;
  };

  // bornes réelles de chaque série : les messages d'indisponibilité doivent
  // annoncer la vraie couverture, pas une couverture supposée
  const bornes = serie => `${serie.y[0]} à ${serie.y[serie.y.length - 1]}`;
  // fenêtre de rythme : on remonte jusqu'à trois ans, sans sortir de la série
  const reculer = (serie, y, pas) => {
    for (let d = pas; d >= 1; d--) if (serie.y.includes(y - d)) return y - d;
    return null;
  };

  const cook = lire(DATA.cook, annee);
  const anCook = reculer(DATA.cook, annee, 3);
  let mentionCuis;
  if (cook === null) mentionCuis = `donnée disponible de ${bornes(DATA.cook)}`;
  else if (anCook === null) mentionCuis = 'première année observée';
  else {
    const rythme = (100 - cook - (100 - lire(DATA.cook, anCook))) / (annee - anCook);
    mentionCuis = `${rythme >= 0 ? '+' : '−'}${nf(Math.abs(rythme), 1)} pt/an depuis ${anCook}`;
  }
  poseKpi('cuis', cook === null ? null : nf(100 - cook, 1), '%', '--crit', mentionCuis);

  const renouv = lire(DATA.renew, annee);
  poseKpi('renouv', renouv === null ? null : nf(renouv, 1), '%', '--warn',
    renouv === null ? `donnée disponible de ${bornes(DATA.renew)}` : 'le bois de feu y est compté');

  const foret = lire(DATA.forest, annee);
  poseKpi('foret', foret === null ? null : nf(foret, 0), 'km²', '--crit',
    foret === null ? '—' : `${nf(lire(K.F1.detail.serie_pct, annee), 1)} % des terres`);

  const foretAvant = lire(DATA.forest, annee - 1);
  const perteAn = foretAvant === null ? null : foretAvant - foret;
  const debutSerie = DATA.forest.y[0];
  const moyenne = annee > debutSerie
    ? (DATA.forest.v[0] - foret) / (annee - debutSerie) : null;
  poseKpi('perte', perteAn === null ? null : nf(perteAn, 1), 'km²', '--crit',
    perteAn === null ? 'première année de la série'
      : `moyenne depuis ${debutSerie} : ${nf(moyenne, 1)} km²/an`);
  const cm = K.C1.mise_a_jour;
  fiche('k-cuis', ['C1'], annee === K.C1.annee ? majTexte(cm.annee, nf(cm.valeur, 1) + ' %') : '');
  fiche('k-renouv', ['C5']);
  fiche('k-foret', ['F1'], repriseForet());
  const m3 = K.F3.mise_a_jour;
  fiche('k-perte', ['F3'], majTexte(m3.annee, `${nf(Math.abs(m3.valeur), 0)} km²/an `
    + (m3.valeur < 0 ? 'regagnés' : 'perdus')));

  tracer('ch-bio', { ind: S.bio.ind, h: 300 });

  tracer('ch-forest', { annee: S.bio.annee, h: 300 });

  const fo = DATA.forest, iAn = fo.y.indexOf(annee);
  const perdu = fo.v[0] - fo.v[iAn];
  dire('say-foret', `En ${annee}, la forêt couvre <b>${nf(fo.v[iAn], 0)} km²</b>`
    + (iAn ? `, soit ${nf(perdu, 0)} km² (${nf(perdu / fo.v[0] * 100, 0)} %) de moins qu'en ${fo.y[0]}` : '')
    + `. ${repriseForet()}`
    + ` La courbe est reconstituée entre deux inventaires : elle ne mesure pas chaque année.`);

  tracer('ch-combustibles', { h: 280 });
  dire('say-ch-combustibles', `Ce avec quoi les ménages cuisinent. En ${K.C3.annee},`
    + ` <b>${nf(K.C3.valeur, 1)} %</b> utilisaient surtout le bois.`);
  tracer('ch-cuisson-milieu', { h: 280 });
  const m2 = K.C2.mise_a_jour;
  dire('say-ch-cuisson-milieu', `Part de la population qui cuisine avec un combustible propre.`
    + ` En ${K.C2.annee} : ${nf(K.C2.detail.urbain, 1)} % en ville, ${nf(K.C2.detail.rural, 1)} % à la`
    + ` campagne. ${majTexte(m2.annee, `${nf(m2.urbain, 1)} % en ville, ${nf(m2.rural, 1)} % à la campagne`)}.`);
}


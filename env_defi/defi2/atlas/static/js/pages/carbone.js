/* Atlas · Page Carbone. */
/* ============================================================
   03 BILAN CARBONE
   ============================================================ */
function renderCarbone() {
  // page sans barre de filtres : le choix du gaz vit dans la carte qu'il pilote.
  // L'inventaire ne couvre qu'une année, et tout est exprimé en Gg CO₂-équivalent.
  fillFilters([], '');
  S.carbone.unite = 'Gg';

  const choix = $('sel-gaz');
  choix.innerHTML = '<span class="seg" role="group" aria-label="Type de gaz">'
    + [['Total', 'Tous gaz'], ['CO2', 'CO₂'], ['CH4', 'CH₄'], ['N2O', 'N₂O']].map(
        ([cle, lib]) => `<button type="button" data-gaz="${cle}" `
          + `aria-pressed="${cle === S.carbone.gaz}">${lib}</button>`).join('')
    + '</span>';
  choix.querySelectorAll('button').forEach(b =>
    b.addEventListener('click', () => { S.carbone.gaz = b.dataset.gaz; renderCarbone(); }));

  const conv = { Gg: v => v, Mt: v => v / 1000, hab: v => v * 1e6 / POP2018 };
  const unit = { Gg: ' Gg', Mt: ' Mt', hab: ' kg' };
  const dec = { Gg: 0, Mt: 2, hab: 1 };
  const g = S.carbone.gaz;
  const tousGaz = g === 'Total';
  $('ttl-gaz').textContent = { Total: 'tous gaz', CO2: 'CO₂ seul', CH4: 'CH₄ seul', N2O: 'N₂O seul' }[g];

  // « Tous gaz » : la carte montre le volume de chaque secteur, gaz par gaz.
  // Un gaz précis : elle montre le classement des secteurs pour ce gaz.
  $('ch-gaz').hidden = !tousGaz;
  $('lg-gaz').hidden = !tousGaz;
  $('ch-sect').hidden = tousGaz;
  dire('src-sect', tousGaz
    ? `Émissions de chaque secteur en Gg, la couleur donnant le gaz. L'agriculture, les forêts et les terres`
      + ` pèsent beaucoup plus que tous les autres secteurs réunis.`
    : `Secteurs classés pour ce seul gaz. Le premier n'est pas le même d'un gaz à l'autre : ${
        Object.values(K.G2.detail.premier_secteur_par_gaz)
          .map(p => `${p.libelle} (${nf(p.part, 0)} %)`).join(', ')} pour le CO₂, le CH₄ puis le N₂O.`);

  if (tousGaz) {
    tracer('ch-gaz', { h: 300 });
  } else {
    tracer('ch-sect', { gaz: GAZ_API[S.carbone.gaz], unite: S.carbone.unite, h: 300 });
  }

  $('k-ges-tot').innerHTML = nf(conv[S.carbone.unite](GES_TOTAL), dec[S.carbone.unite])
    + `<span class="kpi-unit">${unit[S.carbone.unite].trim()}</span>`;

  tracer('ch-co2', { h: 260 });

  const g1 = K.G1.detail.secteurs, secteur = c => g1.find(x => x.cle === c);
  const carte = (cle, ids, val, unite, coul, mention) => {
    $('k-' + cle).innerHTML = val + `<span class="kpi-unit">${unite}</span>`;
    $('m-' + cle).innerHTML = `<span class="dot" style="background:var(${coul})"></span>${mention}`;
    fiche('k-' + cle, ids);
  };
  $('m-ges-x').innerHTML = `<span class="dot" style="background:var(--serious)"></span>inventaire ${K.G1.annee}`;
  fiche('k-ges-tot', ['G1']);
  carte('afat', ['G1'], nf(secteur('afat').part, 1), '%', '--crit', 'agriculture, forêts et terres');
  carte('ener', ['G1'], nf(secteur('energie').valeur_gg, 0), 'Gg', '--warn',
    `${nf(secteur('energie').part, 1)} % du total`);
  carte('elec', ['G3'], nf(K.G3.valeur, 3), 'Mt', '--serious',
    `${K.G3.annee} · ×${nf(K.G3.detail.multiplication, 1)} depuis 1990`);
  dire('say-carb', `CO₂ rejeté par la production d'électricité, en millions de tonnes (Mt). Il a`
    + ` fortement augmenté depuis 1990, mais ne pèse que <b>${nf(K.G4.valeur, 1)} %</b> des émissions`
    + ` du pays en ${K.G4.annee}.`);

  tracer('ch-voisins-co2', { h: 280 });
  dire('say-ch-voisins-co2', `Tonnes de CO₂ par habitant en ${K.G5.annee}, énergies fossiles et ciment`
    + ` seulement. Au Togo : <b>${nf(K.G5.valeur, 2)} t</b>.`);
}


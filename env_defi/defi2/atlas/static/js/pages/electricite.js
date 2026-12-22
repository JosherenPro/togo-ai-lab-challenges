/* Atlas · Page Électricité. */
/* ---------- une année de référence pilote toute la page ---------- */
const ANNEES_ELEC = DATA.elecNat.y.filter(
  y => DATA.elecUrb.y.includes(y) && DATA.elecRur.y.includes(y) && DATA.pop.y.includes(y));

function statsElec(annee) {
  const val = (src, y) => { const i = src.y.indexOf(y); return i < 0 ? null : src.v[i]; };
  const nat = val(DATA.elecNat, annee), urb = val(DATA.elecUrb, annee), rur = val(DATA.elecRur, annee);
  const pop = val(DATA.pop, annee), partRurale = val(DATA.rurPct, annee);
  const popRur = pop * partRurale / 100, popUrb = pop - popRur;
  // déficit compté milieu par milieu : plus juste que taux national × population
  const nonRur = popRur * (1 - rur / 100), nonUrb = popUrb * (1 - urb / 100);
  return { annee, nat, urb, rur, ecart: urb - rur, nonRur, nonUrb,
           nonTotal: nonRur + nonUrb, partDeficit: 100 * nonRur / (nonRur + nonUrb) };
}

function rythmeElec(annee, milieu, pas = 3) {
  const src = { national: DATA.elecNat, urbain: DATA.elecUrb, rural: DATA.elecRur }[milieu];
  const depuis = Math.max(src.y[0], annee - pas);
  const i0 = src.y.indexOf(depuis), i1 = src.y.indexOf(annee);
  return { depuis, valeur: (src.v[i1] - src.v[i0]) / Math.max(1, annee - depuis) };
}

function renderElec() {
  fillFilters([], '');   // page sans barre de filtres : le sélecteur vit dans la carte

  const annee = S.elec.annee;
  const st = statsElec(annee);

  // --- sélecteur, reconstruit à chaque rendu pour rester en phase avec l'état
  const sel = $('sel-annee');
  sel.innerHTML = ANNEES_ELEC.map(y =>
    `<option value="${y}"${y === annee ? ' selected' : ''}>${y}</option>`).join('');
  sel.onchange = () => { S.elec.annee = +sel.value; renderElec(); };

  // --- les quatre indicateurs-clés suivent l'année
  const pose = (id, valeur, unite) =>
    $(id).innerHTML = valeur + `<span class="kpi-unit">${unite}</span>`;
  const mention = (id, couleur, texte) =>
    $(id).innerHTML = `<span class="dot" style="background:var(${couleur})"></span>${texte}`;

  ['nat', 'rur', 'urb', 'def'].forEach((k, i) =>
    $('lb-' + k).textContent = ['Accès national', 'Accès rural', 'Accès urbain',
                                'Ruraux non électrifiés'][i] + ' · ' + annee);

  const base = annee > 2010 ? 2010 : DATA.elecNat.y[0];
  const depuisBase = st.nat - DATA.elecNat.v[DATA.elecNat.y.indexOf(base)];
  pose('k-nat', nf(st.nat, 1), '%');
  mention('m-nat', depuisBase >= 0 ? '--good' : '--crit',
    `${depuisBase >= 0 ? '+' : '−'}${nf(Math.abs(depuisBase), 1)} pts depuis ${base}`);

  const rythR = rythmeElec(annee, 'rural');
  const ecart1998 = DATA.elecUrb.v[0] - DATA.elecRur.v[0];
  dire('say-ecart', `Chaque barre est l'écart entre le taux d'accès en ville et à la campagne.`
    + ` En ${annee} : <b>${nf(st.ecart, 1)} points</b>, contre ${nf(ecart1998, 1)} en ${DATA.elecNat.y[0]} :`
    + ` l'écart ${st.ecart > ecart1998 ? 's’est creusé' : 's’est réduit'}.`);
  pose('k-rur', nf(st.rur, 1), '%');
  mention('m-rur', rythR.valeur >= 1 ? '--good' : '--crit',
    `${rythR.valeur >= 0 ? '+' : '−'}${nf(Math.abs(rythR.valeur), 1)} pt/an depuis ${rythR.depuis}`);

  pose('k-urb', nf(st.urb, 1), '%');
  mention('m-urb', st.urb >= 95 ? '--good' : '--warn',
    st.urb >= 95 ? 'accès presque complet' : 'progression en cours');

  pose('k-def', nf(st.nonRur / 1e6, 2), 'M');
  mention('m-def', '--crit', `${nf(annee === K.E4.annee ? K.E4.valeur : st.partDeficit, 0)} % du déficit national`);
  const me = K.E1.mise_a_jour, avecMaj = annee === K.E1.annee;
  const maj = v => avecMaj ? majTexte(me.annee, nf(v, 1) + ' %') : '';
  fiche('k-nat', ['E1'], maj(me.valeur));
  fiche('k-rur', ['E1'], maj(me.rural));
  fiche('k-urb', ['E1'], maj(me.urbain));
  fiche('k-def', ['E4']);

  // --- courbe d'évolution, repère posé sur l'année choisie
  tracer('ch-elec', { annee: S.elec.annee, h: 320 });

  // --- écart urbain – rural, colonne de l'année choisie en accent
  tracer('ch-gap', { annee: S.elec.annee, h: 190 });

  // --- tableau : rythmes mesurés jusqu'à l'année choisie, cible inchangée
  const cible = K.E6.annee, horizon = cible - annee;
  const rProj = Math.min(100, st.rur + rythR.valeur * horizon);
  const rFacteur = rythR.valeur > 0 ? ((100 - st.rur) / horizon) / rythR.valeur : Infinity;
  const m5 = K.E5.mise_a_jour;
  dire('say-rythme', `Si le rythme ${rythR.depuis}-${annee} continue, seuls <b>${nf(rProj, 0)} %</b> des`
    + ` ruraux auront l'électricité en ${cible}, au lieu de 100 %. Pour y arriver, il faudrait raccorder`
    + ` <b>${isFinite(rFacteur) ? nf(rFacteur, 0) : '∞'} fois</b> plus vite. Le chiffre national combine`
    + ` ville et campagne. C'est un calcul, pas une prévision. ${majTexte(m5.annee,
      `au rythme ${m5.depart}-${m5.fin} (${signe(m5.rythme)} points par an), il faudrait aller`
      + ` ${nf(m5.facteur, 1)} fois plus vite`)}.`);
  // le national projeté se recompose : ville et campagne prolongées séparément
  const projeter = (v, r) => Math.max(0, Math.min(100, v + r * horizon));
  const part = K.E6.detail.part_urbaine / 100;
  const natProj = part * projeter(st.urb, rythmeElec(annee, 'urbain').valeur)
                + (1 - part) * projeter(st.rur, rythR.valeur);
  const lignes = [['National', st.nat, rythmeElec(annee, 'national')],
                  ['Urbain', st.urb, rythmeElec(annee, 'urbain')],
                  ['Rural', st.rur, rythmeElec(annee, 'rural')]];
  $('tbl-rythme').innerHTML = `<table class="tbl tbl-compact"><thead><tr>
      <th>Milieu</th><th class="n">Accès<br>${annee}</th>
      <th class="n">Observé<br>${rythmeElec(annee, 'national').depuis}-${annee}</th>
      <th class="n">Projection<br>${cible}</th><th>Verdict</th></tr></thead><tbody>` +
    lignes.map(([l, v, ryth]) => {
      const obs = ryth.valeur, req = (100 - v) / horizon;
      const fac = req / Math.max(obs, 0.01), proj = l === 'National' ? natProj : v + obs * horizon;
      const sev = fac > 5 ? ['sev-crit', 'Critique'] : fac > 2 ? ['sev-ser', 'Sérieux'] : ['sev-good', 'Atteignable'];
      return `<tr title="Rythme requis ${nf(req, 2)} pt/an — soit ×${nf(fac, 1)} le rythme observé">
        <td class="strong">${l}</td><td class="n">${nf(v, 1)} %</td>
        <td class="n">${obs >= 0 ? '+' : '−'}${nf(Math.abs(obs), 2)}</td>
        <td class="n">${nf(Math.max(0, Math.min(proj, 100)), 1)} %</td>
        <td><span class="sev ${sev[0]}">${sev[1]}</span></td></tr>`;
    }).join('') + '</tbody></table>';

  tracer('ch-coupures', { h: 280 });
  const e8 = K.E8.detail, m8 = K.E8.mise_a_jour, dern = t => t.v[t.v.length - 1];
  const [a0, a1] = e8.coupures_par_mois.y;
  const evol = (t, unite) => `${nf(t.v[0], 1)}${unite} → ${nf(dern(t), 1)}${unite}`;
  dire('say-ch-coupures', `Trois mesures, de ${a0} à ${a1} : coupures par mois`
    + ` (<b>${evol(e8.coupures_par_mois, '')}</b>), entreprises touchées`
    + ` (<b>${evol(e8.entreprises_touchees, ' %')}</b>), ventes perdues`
    + ` (<b>${evol(e8.ventes_perdues, ' %')}</b>).`
    + ` ${majTexte(m8.annee, nf(m8.valeur, 1) + ' % des entreprises touchées')}.`);
  tracer('ch-voisins', { h: 280 });
  tracer('ch-solaire', { h: 300 });
  const soleil = K.T6.detail.stations, maxi = nf(K.T6.valeur, 2);
  dire('say-ch-solaire', `Énergie solaire reçue en moyenne par jour sur un mètre carré`
    + ` (${K.T6.annee}). Plus la barre est longue, plus un panneau solaire peut produire.`
    + ` En tête : <b>${soleil.filter(s => nf(s.valeur, 2) === maxi).map(s => s.station).join(' et ')}</b>`
    + ` (${maxi} ${K.T6.unite}).`);
  const pays = K.E9.detail.pays;
  dire('say-ch-voisins', `Part des habitants qui ont l'électricité en ${K.E9.annee}. Le Togo est`
    + ` <b>${pays.findIndex(p => p.iso3 === 'TGO') + 1}e sur ${pays.length}</b> pays comparés.`);
}


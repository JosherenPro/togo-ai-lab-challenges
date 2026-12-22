/* Atlas · Pages Recommandations et Méthode. */
/* ============================================================
   RECOMMANDATIONS
   ============================================================ */
let _reco = 0, _simu = 0;

async function simuler(q) {
  let r, corps;
  try {
    r = await fetch('api/simulation?' + new URLSearchParams(q));
    corps = await r.json();
  } catch (e) { throw new Error('Calcul indisponible : vérifiez la connexion.'); }
  if (!r.ok) throw new Error(typeof corps.erreur === 'string' ? corps.erreur : 'saisie invalide');
  return corps;
}

async function renderSimulateur() {
  const q = { rural: $('sim-rural').value, urbain: $('sim-urbain').value, horizon: $('sim-horizon').value };
  $('o-rural').textContent = nf(+q.rural, 0) + ' %';
  $('o-urbain').textContent = nf(+q.urbain, 1) + ' %';
  $('o-horizon').textContent = q.horizon;
  const tour = ++_simu;
  try {
    const s = await simuler(q);
    if (tour !== _simu) return;
    $('sim-res').innerHTML = `<p>Accès national obtenu en ${s.horizon} : <b>${nf(s.national, 1)} %</b>.
      Personnes à raccorder : <b>${nf(s.personnes / 1e6, 2)} millions</b>, soit ${nf(s.par_an, 0)} par an,
      ${s.facteur === null ? '—' : nf(s.facteur, 1)} fois le rythme constant. À rythme constant : ${nf(s.rythme_constant.national, 1)} %.
      Calcul, pas prévision.</p>`;
  } catch (e) {
    if (tour === _simu) $('sim-res').textContent = e.message;   // texte brut : jamais d'innerHTML ici
  }
}

async function renderReco() {
  fillFilters([], '');
  const niveaux = K.E7.detail.niveaux_2022;
  const r = $('sim-rural'), u = $('sim-urbain');
  if (!r.min) {
    r.min = niveaux.rural; u.min = niveaux.urbain;
    r.value = K.E7.detail.exemple.rural; u.value = K.E7.detail.exemple.urbain;
    ['sim-rural', 'sim-urbain', 'sim-horizon'].forEach(id => $(id).addEventListener('input', () => {
      renderSimulateur();
      if (id === 'sim-horizon') { S.reco.horizon = +$(id).value; renderReco(); }
    }));
    renderSimulateur();
  }

  const H = S.reco.horizon, tour = ++_reco;
  let proj;
  try {
    proj = (await simuler({ rural: 100, urbain: 100, horizon: H })).rythme_constant;
  } catch (e) {
    voileAttente(false);
    if (tour === _reco) dire('say-reco', e.message);
    return;
  }
  if (tour !== _reco) return;            // un horizon plus récent a été demandé

  const e5 = K.E5.detail.milieux.rural;
  const afat = K.G1.detail.secteurs.find(x => x.cle === 'afat');
  const pose = (cle, ids, lib, val, unite, coul, mention) => {
    $('lb-r-' + cle).textContent = lib;
    $('k-r-' + cle).innerHTML = val + (unite ? `<span class="kpi-unit">${unite}</span>` : '');
    $('m-r-' + cle).innerHTML = `<span class="dot" style="background:var(${coul})"></span>${mention}`;
    fiche('k-r-' + cle, ids);
  };
  const an = K.E5.annee, req = (100 - niveaux.rural) / (H - an);
  pose('ecart', ['E6'], `Écart à l'accès universel en ${H}`, nf(100 - proj.national, 1), 'pts', '--crit',
       `${nf(proj.national, 1)} % à rythme constant`);
  pose('accel', ['E5'], `Accélération rurale requise pour ${H}`, '×' + nf(req / e5.rythme, 0), '', '--crit',
       `${nf(e5.rythme, 1)} contre ${nf(req, 1)} pt/an`);
  pose('bois', ['C1'], `Population sans cuisson propre · ${K.C1.annee}`, nf(K.C1.valeur, 1), '%', '--warn',
       `${signe(K.C4.valeur)} pt/an de cuisson propre`);
  pose('carb', ['G1', 'G4'], `Émissions agriculture, forêts et terres · ${K.G1.annee}`, nf(afat.part, 1), '%', '--serious',
       `l'électricité pèse ${nf(K.G4.valeur, 1)} %`);

  const combustible = nom => { const v = K.C3.detail.combustibles[nom].v; return v[v.length - 1]; };
  const cibles = K.Z8.detail.cibles, noms = cibles.map(c => c.prefecture);
  const gaz = K.G2.detail.premier_secteur_par_gaz;
  const e8 = K.E8, touchees = e8.detail.entreprises_touchees.v;
  const RECOS = [
    { dom: 'Objectifs 1 et 6',
      titre: 'Réserver les nouveaux raccordements à la campagne, en commençant par le solaire au nord',
      constat: `<b>${nf(K.E4.valeur, 0)} %</b> des personnes sans électricité vivent en zone rurale.`,
      decision: `Diriger les nouveaux raccordements vers le rural. Atteindre l'accès universel en
        ${K.E6.annee} y demanderait de multiplier le rythme par ${nf(K.E5.valeur, 0)}.`,
      preuves: [[nf(K.E4.valeur, 0) + ' %', 'du déficit est rural, ' + K.E4.annee],
                ['×' + nf(K.E5.valeur, 0), `rythme rural requis pour ${K.E6.annee}`],
                [nf(K.E7.detail.universel.personnes / 1e6, 1) + ' M', `à raccorder d'ici ${K.E7.annee}`],
                [nf(K.T6.valeur, 2), `${K.T6.unite} à ${K.T6.detail.station}`]] },
    { dom: 'Objectif 1',
      titre: 'Suivre et réduire les coupures',
      constat: `En ${e8.annee}, les entreprises subissaient ${nf(e8.valeur, 1)} coupures par mois.`,
      decision: 'Publier un suivi régulier de la fréquence des coupures et fixer une cible de réduction.',
      preuves: [[nf(e8.valeur, 1), 'coupures par mois, ' + e8.annee],
                [nf(touchees[touchees.length - 1], 1) + ' %', 'des entreprises touchées, ' + e8.annee],
                [nf(e8.mise_a_jour.valeur, 1) + ' %', majTexte(e8.mise_a_jour.annee, 'entreprises touchées')]] },
    { dom: 'Objectifs 2 et 6',
      titre: "Financer la cuisson propre avec l'électrification rurale, et traiter bois et charbon séparément",
      constat: `${nf(K.C1.valeur, 1)} % de la population n'a pas de cuisson propre (${K.C1.annee}).`,
      decision: 'Donner à la cuisson sa ligne et sa cible dans les programmes ruraux, avec une réponse distincte pour le bois et pour le charbon.',
      preuves: [[nf(combustible('Bois'), 1) + ' %', 'des ménages au bois, ' + K.C3.annee],
                [nf(combustible('Charbon de bois'), 1) + ' %', 'au charbon, ' + K.C3.annee],
                [nf(K.C2.detail.rural, 1) + ' %', 'de cuisson propre rurale, ' + K.C2.annee],
                [signe(K.C4.valeur) + ' pt/an', 'de progression'],
                [nf(K.C6.valeur, 1) + ' %', 'au moins des ruraux sans électricité ni cuisson propre'],
                [nf(K.C7.valeur, 1), `${K.C7.unite} de particules fines dans l'air du pays, ${K.C7.annee}`]] },
    { dom: 'Objectifs 5 et 6',
      titre: `Protéger en priorité ${noms.join(', ')}, et régulariser les ${K.Z4.valeur} sites sans date`,
      constat: `Ces préfectures totalisent <b>${nf(K.Z8.valeur, 0)} km²</b> de sites protégés.`,
      decision: "Y concentrer la surveillance et documenter le statut des sites. L'indice ne mesure pas la pression humaine.",
      preuves: [[nf(K.Z8.valeur, 0) + ' km²', `${nf(K.Z8.detail.part_pct, 0)} % de la surface protégée`],
                [K.Z4.valeur, 'sites sans date de classement'],
                [K.Z7.valeur, "tête de l'indice de priorité"]] },
    { dom: 'Objectif 3',
      titre: "Séparer l'action sur le CO₂ (terres) de l'action sur le méthane (industrie, énergie)",
      constat: `Le CO₂ fait ${nf(K.G2.valeur, 1)} % de l'inventaire ${K.G2.annee} ; le premier secteur du méthane
        est ${gaz.ch4.libelle}.`,
      decision: 'Deux plans distincts, et un rapprochement des inventaires avant de fixer des volumes.',
      preuves: [[nf(afat.part, 1) + ' %', 'des émissions : agriculture, forêts et terres'],
                [nf(gaz.ch4.part, 0) + ' %', 'du méthane : ' + gaz.ch4.libelle],
                [nf(K.G4.valeur, 1) + ' %', "du total : l'électricité"],
                [nf(K.G6.valeur, 1) + ' Mt', 'entre deux inventaires']] },
    { dom: 'Objectif 1',
      titre: "Publier des données d'accès et de coupures par préfecture",
      constat: `${K.E1.limite} ${K.E8.limite}`,
      decision: 'Publier chaque année ces deux séries au niveau des préfectures.',
      preuves: [[K.E1.annee, "dernière mesure d'accès du défi"], [K.E8.annee, 'dernière mesure des coupures du défi']] }
  ];

  dire('say-reco', 'Ce sont des recommandations : les chiffres sont vérifiables, les arbitrages se discutent.');
  $('liste-reco').innerHTML = RECOS.map((d, i) => `
    <div class="reco">
      <div>
        <div class="reco-tete">
          <span class="reco-rang">${i + 1}</span>
          <span class="reco-titre">${d.titre}</span>
          <span class="reco-dom">${d.dom}</span>
        </div>
        <p>${d.constat}</p>
        <p><b>Décision.</b> ${d.decision}</p>
      </div>
      <div class="reco-preuve">
        ${d.preuves.map(p => `<div><b>${p[0]}</b>${p[1]}</div>`).join('')}
      </div>
    </div>`).join('');

  tracer('ch-solaire', { h: 300 });
  const soleil = K.T6.detail.stations, maxi = nf(K.T6.valeur, 2);
  dire('say-ch-solaire', `Énergie solaire reçue en moyenne par jour sur un mètre carré`
    + ` (${K.T6.annee}). Plus la barre est longue, plus un panneau solaire peut produire.`
    + ` En tête : <b>${soleil.filter(s => nf(s.valeur, 2) === maxi).map(s => s.station).join(' et ')}</b>`
    + ` (${maxi} ${K.T6.unite}).`);
  tracer('ch-reco', { horizon: H, h: 268 });
  dire('say-traj', `Les courbes prolongent le rythme des trois dernières années (la zone grisée est la`
    + ` projection). En ${H}, le pays arriverait à <b>${nf(proj.national, 1)} %</b> d'accès et la campagne`
    + ` à <b>${nf(proj.rural, 1)} %</b>. C'est un calcul, pas une prévision.`);
}

/* ============================================================
   MÉTHODE ET DONNÉES
   ============================================================ */
function renderMethode() {
  fillFilters([], '');
  const val = v => v === null ? 'deux courbes, sans chiffre unique'
    : typeof v === 'number' ? v.toLocaleString('fr-FR', { maximumFractionDigits: Math.abs(v) >= 1000 ? 0 : 2 }) : v;
  $('tbl-kpi').innerHTML = `<table class="tbl tbl-compact"><thead><tr><th>Id</th><th>Indicateur</th>
    <th class="n">Valeur</th><th>Année</th><th>Sources</th><th>Limite</th></tr></thead><tbody>`
    + Object.entries(K).map(([id, f]) => {
      const m = f.mise_a_jour;
      return `<tr><td>${id}</td><td class="strong">${f.nom}</td>
        <td class="n">${val(f.valeur)} ${f.unite}${m ? `<br>${majTexte(m.annee, val(m.valeur) + (m.mesure ? '<br>' + m.mesure : ''))}` : ''}</td>
        <td>${f.annee}</td><td>${f.sources.join(', ')}</td><td>${f.limite}</td></tr>`;
    }).join('') + '</tbody></table>';
}


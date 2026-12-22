/* Atlas · Page Cartographie. */
/* L'indice de priorité vient du serveur, calculé par le module d'axe. Il était
   recopié ici, et les deux versions ont fini par diverger : la page classait
   encore selon l'ancienne méthode quand les figures suivaient la nouvelle. */
function scored() {
  return DATA.zones;
}
function renderCarto() {
  const regions = ['Toutes', ...[...new Set(DATA.zones.map(z => z.reg))].sort()];
  fillFilters([
    mkChips('Région', regions.map(r => ({ v: r, l: r })), S.carto.region, v => { S.carto.region = v; S.carto.page = 0; renderCarto(); }),
    mkSelect('Superficie minimale', [{ v: 0, l: 'Toutes' }, { v: 1, l: '≥ 1 km²' }, { v: 10, l: '≥ 10 km²' }, { v: 50, l: '≥ 50 km²' }], S.carto.min, v => { S.carto.min = +v; S.carto.page = 0; renderCarto(); }),
    mkSwitch('Sites sans date de classement seulement', S.carto.undoc, v => { S.carto.undoc = v; S.carto.page = 0; renderCarto(); })
  ], '');

  let sites = scored()
    .filter(z => S.carto.region === 'Toutes' || z.reg === S.carto.region)
    .filter(z => z.km2 >= S.carto.min)
    .filter(z => !S.carto.undoc || z.doc);   // `doc` est servi par le serveur

  // --- bascule des stations météo : elles éclairent le rattachement mais
  //     chargent la carte, on doit pouvoir les retirer
  const selStations = $('sel-stations');
  if (selStations) {
    selStations.innerHTML = '<span class="seg" role="group" aria-label="Calques">'
      + [[false, 'Zones'], [true, 'Zones + stations']].map(([v, l]) =>
          `<button type="button" data-st="${v ? 1 : 0}" aria-pressed="${v === S.carto.stations}">${l}</button>`
        ).join('') + '</span>';
    selStations.querySelectorAll('button').forEach(b =>
      b.addEventListener('click', () => { S.carto.stations = b.dataset.st === '1'; renderCarto(); }));
  }

  $('k-sites').innerHTML = sites.length + '<span class="kpi-unit">sites</span>';
  $('m-sites').innerHTML = '<span class="dot" style="background:var(--good)"></span>'
    + new Set(sites.map(z => z.reg)).size + ' régions · '
    + new Set(sites.map(z => z.pref)).size + ' préfectures';
  // le plus étendu suit le filtre : sur une région, ce n'est plus le même site
  const grand = sites.length ? [...sites].sort((a, b) => b.km2 - a.km2)[0] : null;
  $('k-plus-grand').textContent = grand ? grand.nom.replace(/^Forêt classée (de |des |d')?/, '') : '—';
  $('m-plus-grand').innerHTML = '<span class="dot" style="background:var(--s1)"></span>'
    + (grand ? `${nf(grand.km2, 0)} km² · ${grand.reg} / ${grand.pref}` : 'aucun site');
  $('k-km2').innerHTML = nf(sites.reduce((s, z) => s + z.km2, 0), 0) + '<span class="kpi-unit">km²</span>';
  const nonDates = sites.filter(z => z.doc).length;
  $('k-undoc').innerHTML = nonDates + `<span class="kpi-unit">/ ${sites.length}</span>`;
  $('m-undoc').innerHTML = '<span class="dot" style="background:var(--serious)"></span>'
    + (sites.length ? nf(nonDates / sites.length * 100, 0) : 0) + ' % du patrimoine non documenté';
  $('m-km2').innerHTML = '<span class="dot" style="background:var(--warn)"></span>calculée depuis les polygones';
  fiche('k-km2', ['Z2']); fiche('k-undoc', ['Z5']);
  tracer('ch-map', { ...FILTRES_CARTO(), h: 560 });
  const surfaceVue = sites.reduce((a, z) => a + z.km2, 0);
  const parRegion = {};
  sites.forEach(z => { parRegion[z.reg] = (parRegion[z.reg] || 0) + z.km2; });
  const tete = Object.entries(parRegion).sort((a, b) => b[1] - a[1])[0];
  const plusGrand = sites.length ? [...sites].sort((a, b) => b.km2 - a.km2)[0] : null;
  dire('say-map', !sites.length ? `Aucun site ne répond à ce filtre.`
    : `Chaque rond est un site protégé : plus il est gros, plus le site est grand ; plus il est foncé,`
      + ` plus il est prioritaire. `
      + (S.carto.region === 'Toutes'
        ? `<b>${sites.length} sites</b> pour ${nf(surfaceVue, 0)} km², dont`
          + ` ${nf(tete[1] / surfaceVue * 100, 0)} % dans la région ${tete[0]}.`
        : `${S.carto.region} : <b>${sites.length} site${sites.length > 1 ? 's' : ''}</b> pour`
          + ` ${nf(surfaceVue, 0)} km², le plus étendu étant ${plusGrand.nom} avec ${nf(plusGrand.km2, 1)} km².`));

  const classes = [...sites].filter(z => z.km2 >= 1).sort((a, b) => b.score - a.score);
  const top = classes.slice(0, 10);
  const pg = pagineur(classes.length, S.carto.page,
                      p => { S.carto.page = p; renderCarto(); });
  S.carto.page = pg.page;
  $('tbl-top10').innerHTML = `<table class="tbl tbl-compact"><thead><tr>
    <th>#</th><th>Site</th><th>Région · préfecture</th><th class="n">Superficie</th>
    <th class="n">Température max</th><th>Classement</th><th style="min-width:112px">Priorité</th></tr></thead><tbody>` +
    (classes.length ? classes.slice(pg.debut, pg.fin).map((z, i) => `<tr>
      <td class="n" style="width:22px">${pg.debut + i + 1}</td>
      <td class="strong">${z.nom}</td>
      <td>${z.reg} · ${z.pref}</td>
      <td class="n">${nf(z.km2, 1)} km²</td>
      <td class="n">${(t => `${nf(t.tmax, 1)} °C
        <div style="color:var(--ink-3);font-size:10.5px;margin-top:1px">${t.station}</div>`)(stationProche(z.lon, z.lat))}</td>
      <td>${z.doc ? '<span class="sev sev-warn">Non documenté</span>' : z.date}</td>
      <td><div style="display:flex;align-items:center;gap:9px">
        <span class="minibar-track" style="flex:1;min-width:44px"><span class="minibar" style="width:${z.score}%"></span></span>
        <span style="font-family:var(--f-mono);font-size:12px;color:var(--ink);min-width:32px;text-align:right">${nf(z.score, 1)}</span>
      </div></td></tr>`).join('') : '<tr><td colspan="7">Aucun site ne correspond à ces filtres.</td></tr>') +
    '</tbody></table>' + pg.html;
  pg.brancher($('tbl-top10'));

  tracer('ch-region', { ...FILTRES_CARTO(), h: 300 });
  const surfacePays = DATA.zones.reduce((a, z) => a + z.km2, 0);
  dire('say-reg', !tete ? `Aucune surface à répartir avec ce filtre.`
    : Object.keys(parRegion).length > 1
      ? `Surface protégée additionnée par région. <b>${tete[0]}</b> arrive en tête :`
        + ` ${nf(tete[1], 0)} km² sur ${nf(surfaceVue, 0)}, soit ${nf(tete[1] / surfaceVue * 100, 0)} %.`
      : (sites.length > 1
          ? `Les ${sites.length} sites affichés totalisent`
          : `Le site affiché totalise`)
        + ` <b>${nf(surfaceVue, 1)} km²</b>, soit ${nf(surfaceVue / surfacePays * 100, 1)} %`
        + ` de la surface des sites cartographiés.`);

  tracer('ch-taille', { ...FILTRES_CARTO(), h: 236 });
  const cumul = top.reduce((a, z) => a + z.km2, 0);
  dire('say-top', !top.length
    ? `Aucun site de plus d'un kilomètre carré ne répond à ce filtre.`
    : top.length === 1
      ? `Un seul site dépasse le kilomètre carré ici : ${top[0].nom}, ${nf(cumul, 0)} km².`
      : `Du plus urgent au moins urgent. La note tient compte de la taille, du statut administratif`
        + ` (date de classement ou contour manquants) et de la chaleur locale. Les ${top.length}`
        + ` premiers couvrent <b>${nf(cumul, 0)} km²</b>, soit ${nf(cumul / surfaceVue * 100, 0)} %`
        + ` de la surface affichée.`);

  const petits = sites.filter(z => z.km2 < 10).length;
  const gros = sites.filter(z => z.km2 >= 50);
  dire('say-taille', sites.length
    ? `Nombre de sites selon leur taille. La plupart sont petits : <b>${petits} sur ${sites.length}</b>`
      + ` font moins de 10 km². Les ${gros.length} plus grands couvrent à eux seuls`
      + ` ${nf(gros.reduce((a, z) => a + z.km2, 0) / surfaceVue * 100, 0)} % de la surface.`
    : `Aucun site ne répond à ce filtre.`);
}


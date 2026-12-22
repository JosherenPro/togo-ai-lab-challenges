"""Contrôles de cohérence de la couche de données.

Deux familles de vérifications :

1. **la source est bien lue** — les séries ont la bonne longueur, les bonnes
   bornes, et les pièges connus du fichier WDI sont bien désamorcés ;
2. **l'application et les notebooks disent la même chose** — la géométrie des
   zones protégées est écrite deux fois, une fois pour le serveur et une fois
   pour l'analyse. C'est délibéré : un serveur web n'a pas à hériter des
   contournements numpy d'un environnement Jupyter. Ce test est la contrepartie
   de ce choix — si les deux divergent, il échoue.

Lancement :

    cd app
    python -m pytest tests -q
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

RACINE_APP = Path(__file__).resolve().parents[1]
if str(RACINE_APP) not in sys.path:
    sys.path.insert(0, str(RACINE_APP))

import donnees  # noqa: E402
from donnees import ges, source, zones  # noqa: E402


@pytest.fixture(scope="module")
def bloc():
    return donnees.construire()


# =============================================================================
# 1. La source est lue correctement
# =============================================================================
def test_fichiers_presents():
    assert source.verifier_fichiers() == []


def test_ligne_hxl_retiree():
    """La ligne HXL rendrait toute la colonne `Year` non numérique."""
    wdi = source.charger_wdi()
    assert not (wdi["Country ISO3"] == "#country+code").any()
    assert wdi["Year"].dtype.kind in "if"


def test_doublons_desamorces():
    """`EG.ELC.ACCS.ZS` apparaît trois fois par année dans la source.

    Sans dédoublonnage, la série sortirait avec 75 points au lieu de 25 — et la
    population urbaine serait doublée alors que la rurale ne le serait pas.
    """
    brut = source.charger_wdi()
    triples = brut[brut["Indicator Code"] == "EG.ELC.ACCS.ZS"]
    assert len(triples) > triples["Year"].nunique(), "le piège a disparu du jeu"
    assert len(source.serie("EG.ELC.ACCS.ZS")["y"]) == triples["Year"].nunique()


@pytest.mark.parametrize("cle, points, bornes", [
    ("elecNat", 25, (1998, 2022)),
    ("elecRur", 25, (1998, 2022)),
    ("elecUrb", 25, (1998, 2022)),
    ("cook", 23, (2000, 2022)),
    ("forest", 32, (1990, 2021)),
    ("ghg", 33, (1990, 2022)),
    ("pop", 26, (1998, 2023)),
    ("co2elec", 33, (1990, 2022)),
    ("biomass", 44, (1971, 2014)),
])
def test_series(bloc, cle, points, bornes):
    """Longueur et bornes de chaque série servie au tableau de bord."""
    serie = bloc[cle]
    assert len(serie["y"]) == len(serie["v"]) == points
    assert (serie["y"][0], serie["y"][-1]) == bornes
    assert serie["y"] == sorted(serie["y"]), "années non ordonnées"


def test_valeurs_connues(bloc):
    """Quelques valeurs de référence, pour détecter un décalage de colonne."""
    assert bloc["elecNat"]["v"][-1] == pytest.approx(57.2, abs=0.05)
    assert bloc["elecRur"]["v"][-1] == pytest.approx(25.0, abs=0.05)
    assert bloc["elecUrb"]["v"][-1] == pytest.approx(96.5, abs=0.05)
    assert bloc["forest"]["v"][-1] == pytest.approx(12063.1, abs=0.5)


# =============================================================================
# 2. Températures
# =============================================================================
def test_temperatures(bloc):
    t = bloc["temps"]
    assert len(t["cities"]) == 10
    assert len(t["years"]) == 7
    assert len(t["mois"]) == 84, "sept ans de relevés mensuels"
    for ville in t["cities"]:
        assert len(t["max"][ville]) == 7
        assert len(t["min"][ville]) == 7
        assert len(t["monthly"]["max"][ville]) == 12
        assert len(t["mensuel"]["max"][ville]) == 84


def test_maximales_au_dessus_des_minimales(bloc):
    """Contrôle de bon sens : une maximale sous une minimale = mesures inversées."""
    t = bloc["temps"]
    for ville in t["cities"]:
        for hautes, basses in zip(t["max"][ville], t["min"][ville]):
            assert hautes > basses, ville


# =============================================================================
# 3. Inventaire des gaz
# =============================================================================
def test_additivite_des_gaz():
    """Les trois gaz somment au total de leur secteur.

    C'est ce contrôle qui établit que les valeurs sont en Gg CO₂-équivalent et
    non en tonnes de gaz : sinon le méthane, 28 fois plus réchauffant, ne
    pourrait pas s'additionner au CO₂.
    """
    ecarts = ges.controle_additivite(ges.charger())
    assert ecarts.abs().max() <= ges.TOLERANCE_GG


def test_total_ges(bloc):
    assert bloc["ges"]["total"] == pytest.approx(40843.34, abs=0.05)


# =============================================================================
# 4. Zones protégées — et accord avec les notebooks
# =============================================================================
def test_geometries_simples():
    """Aucune partie multiple — la condition qui autorise Gauss à plat.

    Les anneaux intérieurs, eux, sont permis : ils sont retranchés. Le jeu en
    compte exactement un, sur Asrama. L'audit précédent découpait sur « ),( »
    sans tolérer l'espace et ne le voyait pas ; le test affirmait donc une
    propriété fausse. On verrouille ici la valeur réelle.
    """
    import pandas as pd
    from axes.cartographie import indicateurs as carto
    audit = carto.auditer_geometries(pd.read_csv(source.FICHIERS["zones"]))
    assert audit["parties"].max() == 1
    porteurs = audit[audit["anneaux_interieurs"] > 0]["site"].tolist()
    assert porteurs == ["Asrama"], porteurs


def test_anneau_interieur_retranche():
    """L'anneau d'Asrama sort du calcul de surface, pas du tracé extérieur."""
    import pandas as pd
    from axes.cartographie import indicateurs as carto
    brut = pd.read_csv(source.FICHIERS["zones"])
    wkt = brut.loc[brut["etab_nom"] == "Asrama", "geometry"].iloc[0]
    parties = carto.anneaux(wkt)
    assert len(parties) == 2, "Asrama doit porter deux anneaux"
    assert len(carto.sommets(wkt)) == len(parties[0]), "le tracé est l'extérieur"
    brute = carto.aire_km2(parties[0])
    assert carto.aire_km2_nette(wkt) == pytest.approx(brute - carto.aire_km2(parties[1]))


def test_zones(bloc):
    z = bloc["zones"]
    assert len(z) == 53
    assert all(0 <= s["lon"] <= 2 for s in z), "longitudes hors du Togo"
    assert all(6 <= s["lat"] <= 11.2 for s in z), "latitudes hors du Togo"
    surface = sum(s["km2"] for s in z)
    assert 900 < surface < 930, f"surface protégée inattendue : {surface:.1f} km²"


def test_accord_avec_les_notebooks(bloc):
    """La géométrie est écrite deux fois : les deux doivent donner le même résultat.

    Si ce test échoue, c'est qu'une des deux implémentations a été modifiée sans
    l'autre — et les chiffres du serveur ne correspondent plus à ceux de
    l'analyse.

    La comparaison passe par un sous-processus : les deux couches nomment leur
    module de données `donnees`, les charger dans le même interpréteur ferait
    résoudre l'un à la place de l'autre. Elles ne tournent jamais ensemble en
    vrai non plus.
    """
    import json
    import subprocess

    # les données sont maintenant dans l'application : la racine du dépôt est
    # deux niveaux au-dessus de `app/donnees/opendata_togo`
    module = RACINE_APP.parent / "notebooks" / "cartographie"
    if not (module / "indicateurs.py").is_file():
        pytest.skip("module notebook absent")

    programme = (
        "import sys, json;"
        f"sys.path.insert(0, r'{module}');"
        "import indicateurs as ind;"
        "t = ind.table_sites();"
        "print(json.dumps({r['site']: [r['superficie_km2'], r['lon'], r['lat']]"
        " for _, r in t.iterrows()}))"
    )
    # `cwd` sur le dossier du notebook : sinon `app/donnees` est visible depuis
    # le répertoire courant et prend la place du `donnees.py` de l'axe 01.
    sortie = subprocess.run([sys.executable, "-c", programme], cwd=module,
                            capture_output=True, text=True, encoding="utf-8")
    assert sortie.returncode == 0, sortie.stderr[-800:]
    reference = json.loads(sortie.stdout.strip().splitlines()[-1])

    assert len(reference) == len(bloc["zones"])
    for site in bloc["zones"]:
        km2, lon, lat = reference[site["nom"]]
        assert site["km2"] == pytest.approx(km2, abs=0.01), site["nom"]
        assert site["lon"] == pytest.approx(lon, abs=0.0001), site["nom"]
        assert site["lat"] == pytest.approx(lat, abs=0.0001), site["nom"]

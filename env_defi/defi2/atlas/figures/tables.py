"""Tables de travail de chaque axe, chargées une fois, et filtre des sites."""

from __future__ import annotations

import functools

import pandas as pd

from axes import socle as dn
from axes.biomasse import indicateurs as bio_ind
from axes.carbone import indicateurs as car_ind
from axes.cartographie import indicateurs as geo_ind
from axes.climat import indicateurs as cli_ind
from axes.electricite import indicateurs as ele_ind, visuels as ele_vis

design = ele_vis
design.apply_theme(default=True)


@functools.lru_cache(maxsize=1)
def _wdi() -> pd.DataFrame:
    return dn.load_wdi()


@functools.lru_cache(maxsize=1)
def _electricite() -> pd.DataFrame:
    return ele_ind.build_access_table(_wdi())


@functools.lru_cache(maxsize=1)
def _biomasse() -> pd.DataFrame:
    return bio_ind.build_table(_wdi())


@functools.lru_cache(maxsize=1)
def _carbone() -> tuple[pd.DataFrame, pd.Series, float]:
    inv = car_ind.charger_inventaire()
    co2 = car_ind.charger_co2_electricite()
    return inv, co2, car_ind.population(_wdi())


@functools.lru_cache(maxsize=1)
def _temperatures() -> pd.DataFrame:
    return cli_ind.charger_temperatures()


@functools.lru_cache(maxsize=1)
def _sites() -> pd.DataFrame:
    return geo_ind.table_sites()


@functools.lru_cache(maxsize=1)
def _contours() -> dict:
    return geo_ind.contours()


def sites_filtres(region: str = "Toutes", surface_min: float = 0.0,
                  sans_date: bool = False) -> pd.DataFrame:
    """Les sites retenus par la barre de filtres de la page Cartographie."""
    vue = _sites()
    if region and region != "Toutes":
        vue = vue[vue.region == region]
    vue = vue[vue.superficie_km2 >= surface_min]
    if sans_date:
        vue = vue[~vue.documente]
    return vue

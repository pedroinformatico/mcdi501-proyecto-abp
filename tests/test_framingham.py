"""Pruebas de resultados y exportación del aporte de Felipe."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pytest

from analysis.framingham import analizar, guardar_figuras


@pytest.fixture(scope="module")
def exploracion():
    tablas, figuras = analizar()
    yield tablas, figuras
    for _, figura, _ in figuras:
        plt.close(figura)


def test_descriptivos(exploracion):
    tablas, _ = exploracion
    num = tablas["Descriptiva numérica"]
    assert len(num) == 8
    assert num.loc["age", "mean"] == pytest.approx(49.5849457)
    assert num.loc["glucose", "faltantes"] == 388
    freq = tablas["Frecuencias categóricas"]
    assert len(freq["variable"].unique()) == 8
    assert freq.groupby("variable")["porcentaje"].sum().to_list() == pytest.approx([100] * 8)
    eventos = freq[freq["variable"].eq("TenYearCHD")].set_index("categoría")
    assert eventos.loc[1, "n"] == 644
    assert eventos["n"].sum() == 4238


def test_bivariados(exploracion):
    tablas, _ = exploracion
    correlacion = tablas["Correlación punto-biserial con TenYearCHD"]
    assert correlacion["r"].abs().idxmax() == "age"
    assert correlacion.loc["age", "r"] == pytest.approx(0.23, abs=0.005)
    tasas = tablas["Frecuencias y porcentaje de evento por categoría"]
    assert len(tasas["variable"].unique()) == 7
    assert (tasas["n"] == tasas["Sin evento"] + tasas["Con evento"]).all()
    assert tasas["% con evento"].to_list() == pytest.approx((100 * tasas["Con evento"] / tasas["n"]).to_list())


def test_tasas_del_informe(exploracion):
    tablas, _ = exploracion
    edades = tablas["Proporción de eventos por tramo de edad"]
    assert edades.index.to_list() == ["<40", "40–49", "50–59", "60+"]
    assert edades["porcentaje"].round(1).iloc[[0, -1]].to_list() == [4.1, 27.7]
    tabaco = tablas["Proporción de eventos según tabaquismo"]
    assert tabaco["porcentaje"].round(1).to_list() == [14.5, 15.9]


def test_exporta_cuatro_figuras(exploracion, tmp_path):
    _, figuras = exploracion
    guardar_figuras(figuras, tmp_path)
    png = list((tmp_path / "figuras").glob("*.png"))
    assert sorted(p.stem for p in png) == ["01_desenlace_y_faltantes", "02_distribuciones",
                                           "03_correlaciones", "04_eventos_por_edad_y_tabaquismo"]
    assert all(p.read_bytes().startswith(b"\x89PNG\r\n\x1a\n") for p in png)
    assert (tmp_path / "lectura_figuras.md").read_text(encoding="utf-8").count("**Figura ") == 4

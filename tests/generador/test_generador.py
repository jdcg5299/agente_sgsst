"""Tests del catálogo expuesto por el generador (hallazgos 5.10, 5.11 y 5.18).

La fidelidad del catálogo contra el `.xls` oficial vive en
`tests/domain/test_catalogo_entregables.py`; aquí se verifica la vista que usan web y CLI.
"""

from __future__ import annotations

from agente_sgsst.generador import cargar_catalogo, documentos_aplicables_por_capitulo


class TestCatalogoDelGenerador:
    def test_60_numerales_mas_2_complementarios(self):
        catalogo = cargar_catalogo()
        assert len(catalogo) == 62
        assert list(catalogo)[0] == "1.1.1"
        assert list(catalogo)[-2:] == ["INF-01", "INF-02"]

    def test_forma_de_cada_documento(self):
        info = cargar_catalogo()["4.2.5"]
        assert info["estandar"] == "4.2.5"
        assert info["tipo"] == "Excel"
        assert info["codigo"] == "FT-SST-049"
        assert info["carpeta"] == "02_HACER/2.4_Operacion_Seguridad"
        assert info["usa_resultados"] is False

    def test_informes_con_resultados_del_motor(self):
        catalogo = cargar_catalogo()
        assert catalogo["2.3.1"]["usa_resultados"] is True
        assert catalogo["INF-01"]["estandar"] == "N/A"

    def test_no_quedan_claves_d_0xx(self):
        assert not any(clave.startswith("D-") for clave in cargar_catalogo())


class TestFiltradoPorCapitulo:
    def test_capitulo_i(self):
        assert set(documentos_aplicables_por_capitulo("Capítulo I")) == {
            "1.1.1",
            "1.1.4",
            "1.2.1",
            "2.4.1",
            "3.1.4",
            "4.1.1",
            "4.2.1",
            "2.3.1",
            "INF-01",
            "INF-02",
        }

    def test_capitulo_iii_genera_el_catalogo_completo(self):
        assert set(documentos_aplicables_por_capitulo("Capítulo III")) == set(cargar_catalogo())


def test_generar_sin_datos_de_empresa_no_usa_capitulo_por_defecto():
    """Hallazgo 5.21 / CE-12: sin trabajadores ni riesgo válidos no se genera nada."""
    import pytest

    from agente_sgsst.generador import generar_documentos_por_capitulo

    contexto = {
        "empresa": {"razon_social": "X", "total_trabajadores": 0, "clase_riesgo_arl": ""},
        "estado_sistema": {"capitulo_aplicable": "", "documentos_generados": []},
    }
    with pytest.raises(ValueError, match="Configure"):
        generar_documentos_por_capitulo(contexto)

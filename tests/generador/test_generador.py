"""Tests del catálogo documental (hallazgos 5.10 y 5.11)."""

from __future__ import annotations

from agente_sgsst.generador import (
    cargar_catalogo,
    _codigo_formato,
    _numeral_documento,
    documentos_aplicables_por_capitulo,
)


class TestCatalogoNormalizado:
    def test_catalogo_tiene_60_documentos(self):
        catalogo = cargar_catalogo()
        assert len(catalogo) == 60

    def test_identificadores_estandar(self):
        catalogo = cargar_catalogo()
        for doc_id in ("D-001", "D-014", "D-036", "D-060"):
            assert doc_id in catalogo

    def test_codigo_ft_sst_normalizado(self):
        assert _codigo_formato("D-001") == "FT-SST-002"  # Acta del Responsable
        assert _codigo_formato("D-014") == "FT-SST-001"  # Diagnóstico inicial
        assert _codigo_formato("D-012") == "FT-SST-012"
        assert _codigo_formato("D-036") == "FT-SST-036"
        assert _codigo_formato("D-060") == "FT-SST-060"

    def test_numeral_desde_estandar_compuesto(self):
        assert _numeral_documento({"estandar": "3.3.1 - 3.3.6"}) == "3.3.1"
        assert _numeral_documento({"estandar": "4.1.1"}) == "4.1.1"
        assert _numeral_documento({"estandar": "N/A"}) is None


class TestFiltradoPorCapitulo:
    def test_capitulo_i_solo_los_7_estandares(self):
        # Res. 0312 Cap I (Art. 3): 7 estándares mínimos + siempre diagnóstico/informes.
        # Mapeados a los numerales oficiales de la Tabla de Valores: 1.1.1 (responsable),
        # 1.1.4 (afiliación SS), 1.2.1 (capacitación), 2.4.1 (plan anual), 3.1.4
        # (evaluaciones médicas), 4.1.1 (identificación de peligros), 4.2.1 (medidas).
        aplicables = set(documentos_aplicables_por_capitulo("Capítulo I"))
        assert aplicables == {
            "D-001",  # 1.1.1 Responsable SG-SST
            "D-004",  # 1.1.4 Afiliación SS
            "D-009",  # 1.2.1 Capacitación
            "D-015",  # 2.4.1 Plan Anual de Trabajo
            "D-026",  # 3.1.4 Evaluaciones médicas ocupacionales
            "D-036",  # 4.1.1 Identificación de peligros (IPARV)
            "D-040",  # 4.2.1 Medidas de prevención y control
            "D-014",  # Diagnóstico (siempre)
            "D-058",
            "D-059",
            "D-060",  # Informes ejecutivos (siempre)
        }

    def test_capitulo_iii_genera_el_catalogo_completo(self):
        catalogo = cargar_catalogo()
        aplicables = set(documentos_aplicables_por_capitulo("Capítulo III"))
        assert aplicables == set(catalogo.keys())

    def test_todo_documento_cumple_el_estandar_o_es_informe(self):
        catalogo = cargar_catalogo()
        for doc_id, info in catalogo.items():
            numeral = _numeral_documento(info)
            assert numeral is not None or doc_id in {"D-058", "D-059", "D-060"}, doc_id


class TestTipoSalida:
    """Tipo de salida por documento según la columna L del instrumento oficial."""

    EXCEL_ESPERADOS = {
        "D-003",
        "D-007",
        "D-009",
        "D-013",
        "D-015",
        "D-016",
        "D-017",
        "D-018",
        "D-023",
        "D-033",
        "D-034",
        "D-035",
        "D-043",
        "D-044",
        "D-045",
        "D-050",
        "D-051",
        "D-052",
        "D-053",
        "D-054",
        "D-055",
        "D-056",
        "D-057",
    }

    def test_solo_los_documentos_con_l_excel_son_excel(self):
        catalogo = cargar_catalogo()
        excel = {doc_id for doc_id, info in catalogo.items() if info["tipo"] == "Excel"}
        assert excel == self.EXCEL_ESPERADOS

    def test_l_vacia_o_na_es_word_por_defecto(self):
        catalogo = cargar_catalogo()
        for doc_id in ("D-004", "D-011", "D-014", "D-024", "D-026", "D-058", "D-060"):
            assert catalogo[doc_id]["tipo"] == "Word", doc_id

    def test_todo_excel_declara_estructura_valida(self):
        catalogo = cargar_catalogo()
        estructuras = {"presupuesto", "cronograma", "medicion", "registro", "matriz", "informe"}
        for doc_id, info in catalogo.items():
            if info["tipo"] == "Excel":
                assert info["estructura"] in estructuras, doc_id
            else:
                assert info["estructura"] is None, doc_id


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

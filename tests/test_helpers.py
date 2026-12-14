"""Unit tests for shared Python utilities."""
import numpy as np
import pytest

from shared.python import categorize_kol_tier, clean_text, deep_get, extract_hashtags, first_non_null, to_numeric
from shared.python.excel_exporter import export_report_excel
import importlib.util
from pathlib import Path

_kpi_spec = importlib.util.spec_from_file_location(
    "kpi_calculator",
    Path(__file__).resolve().parents[1] / "projects" / "05-social-media-reporting" / "src" / "kpi_calculator.py",
)
_kpi_mod = importlib.util.module_from_spec(_kpi_spec)
_kpi_spec.loader.exec_module(_kpi_mod)
kpi_summary = _kpi_mod.kpi_summary
project_kpi = _kpi_mod.project_kpi


def test_first_non_null():
    assert first_non_null(None, "", 5, 10) == 5
    assert first_non_null(np.nan, "", None) is None


def test_clean_text():
    assert clean_text("  hello   world  ") == "hello world"
    assert clean_text(None) == ""


def test_deep_get():
    d = {"a": {"b": {"c": 1}}}
    assert deep_get(d, ("a", "b", "c")) == 1
    assert deep_get(d, [("a", "x"), ("a", "b", "c")]) == 1
    assert deep_get(d, ("a", "b", "z"), default="missing") == "missing"


def test_extract_hashtags():
    text = "Great recipe #HealthyFood #EasyCook #HEALTHYFOOD"
    tags = ["HealthyFood", "foodie"]
    assert extract_hashtags(text, tags) == "healthyfood, foodie, easycook"


def test_to_numeric():
    assert np.isnan(to_numeric("abc"))
    assert to_numeric("42") == 42


def test_categorize_kol_tier():
    assert categorize_kol_tier(5_000) == "Nano"
    assert categorize_kol_tier(50_000) == "Micro"
    assert categorize_kol_tier(500_000) == "Macro"
    assert categorize_kol_tier(2_000_000) == "Mega"
    assert categorize_kol_tier(None) == "Unknown"


def test_kpi_summary():
    import pandas as pd

    s = pd.Series([10, 20, 30, 40, 50])
    result = kpi_summary(s)
    assert result["median"] == 30
    assert result["p75"] == 40
    assert result["p90"] == 46.0


def test_project_kpi():
    assert project_kpi(100, 10) == 1000


# Excel export smoke test without openpyxl internals
def test_export_report_excel(tmp_path):
    import pandas as pd

    out = tmp_path / "test.xlsx"
    export_report_excel(out, {"sheet1": pd.DataFrame({"a": [1, 2]})})
    assert out.exists()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

import json
from pathlib import Path

import pytest

from config.signal_registry import (
    AGGREGATE_SUFFIXES, SIGNALS_BY_STREAM, build_column_to_signal,
    check_registry, roll_up_to_signals)

FEATURE_MAP = (Path(__file__).resolve().parents[4]
               / "risk-service" / "models" / "feature_map.json")


def test_tricky_names_map_correctly():
    columns = {
        "Clinical": ["peak__pef_max_mean_mean", "sym__daily_night_symp_trend_sign"],
        "Medication": ["med__n_inhalers"],
    }
    mapping = build_column_to_signal(columns)
    assert mapping["peak__pef_max_mean_mean"] == "peak__pef_max_mean"
    assert mapping["sym__daily_night_symp_trend_sign"] == "sym__daily_night_symp"
    assert mapping["med__n_inhalers"] == "med__n_inhalers"


def test_unknown_column_is_rejected():
    with pytest.raises(ValueError):
        build_column_to_signal({"IoT": ["watch__hr_value_median"]})


@pytest.mark.skipif(not FEATURE_MAP.is_file(), reason="C1 feature_map.json not found")
def test_full_bundle_columns_map_cleanly():
    columns = json.loads(FEATURE_MAP.read_text())
    mapping = build_column_to_signal(columns)
    check_registry(columns, mapping)
    assert len(mapping) == 182
    assert len(set(mapping.values())) == 42


def test_roll_up_keeps_the_total():
    mapping = build_column_to_signal({"Static": ["static__pack_years"],
                                      "IoT": ["watch__hr_value_last", "watch__hr_value_mean"]})
    totals = roll_up_to_signals(
        {"watch__hr_value_last": 0.2, "watch__hr_value_mean": -0.05,
         "static__pack_years": 0.1}, mapping)
    assert totals["watch__hr_value"] == pytest.approx(0.15)
    assert sum(totals.values()) == pytest.approx(0.25)
from __future__ import annotations

from typing import Dict, List, Mapping, Sequence

SOURCE_MODEL_VERSION = "geneair_c01_render_v2_traditional_trend"

AGGREGATE_SUFFIXES = ("_last", "_mean", "_slope", "_delta", "_trend_sign")

SIGNALS_BY_STREAM: Dict[str, List[str]] = {
    "IoT": [
        "watch__hr_value", "watch__steps_value", "watch__intensity_value",
        "env__temperature", "env__pressure", "env__humidity", "env__wind_speed",
        "env__aqi", "env__co", "env__no", "env__no2", "env__o3", "env__so2",
        "env__pm2_5", "env__pm10", "env__nh3",
        "env__grass_pollen_ord", "env__tree_pollen_ord", "env__weed_pollen_ord",
    ],
    "Clinical": [
        "peak__pef_max_mean", "peak__pef_max_min", "peak__pef_max_max",
        "peak__pefs_mean", "peak__peakflow_sessions",
        "peak__pef_expected_ratio", "peak__pef_best_ratio",
        "sym__daily_night_symp", "sym__daily_day_symp",
        "sym__daily_limit_activity", "sym__daily_symptom_score",
        "sym__daily_trigger_count",
    ],
    "Medication": [
        "med__daily_prev_inhaler", "med__daily_relief_inhaler",
        "inh__inhaler_events", "inh__inhaler_types",
        "med__n_inhalers",
    ],
    "Static": [
        "static__bmi_range", "static__age_diagnosed_range",
        "static__max_pef_expected", "static__pack_years",
        "static__severity", "static__pef_best",
    ],
}

# These arrive as one column each, with no aggregate suffix.
SINGLE_VALUE_SIGNALS = frozenset({
    "med__n_inhalers",
    "static__bmi_range", "static__age_diagnosed_range",
    "static__max_pef_expected", "static__pack_years",
    "static__severity", "static__pef_best",
})

EXPECTED_SIGNAL_COUNTS = {"IoT": 19, "Clinical": 12, "Medication": 5, "Static": 6}
TOTAL_SIGNALS = 42

SIGNAL_TO_STREAM: Dict[str, str] = {
    signal: stream
    for stream, signals in SIGNALS_BY_STREAM.items()
    for signal in signals
}


def build_column_to_signal(columns_by_stream: Mapping[str, Sequence[str]]) -> Dict[str, str]:
    """Map every model column to the one signal it belongs to."""
    column_to_signal: Dict[str, str] = {}
    for stream, columns in columns_by_stream.items():
        if stream not in SIGNALS_BY_STREAM:
            raise ValueError(f"Unknown stream {stream!r}; registry has {list(SIGNALS_BY_STREAM)}")
        for column in columns:
            matches = [
                signal for signal in SIGNALS_BY_STREAM[stream]
                if column == signal
                or any(column == signal + suffix for suffix in AGGREGATE_SUFFIXES)
            ]
            if len(matches) != 1:
                raise ValueError(
                    f"{stream}: column {column!r} matched {len(matches)} signals {matches}; "
                    f"expected exactly one.")
            if column in column_to_signal:
                raise ValueError(f"Column {column!r} appears more than once across streams.")
            column_to_signal[column] = matches[0]
    return column_to_signal


def check_registry(columns_by_stream: Mapping[str, Sequence[str]],
                   column_to_signal: Mapping[str, str]) -> None:
    """Raise if the registry and the bundle's columns disagree on counts."""
    if set(columns_by_stream) != set(SIGNALS_BY_STREAM):
        raise ValueError(f"Bundle streams {sorted(columns_by_stream)} != "
                         f"registry streams {sorted(SIGNALS_BY_STREAM)}")

    for stream, expected in EXPECTED_SIGNAL_COUNTS.items():
        actual = len(SIGNALS_BY_STREAM[stream])
        if actual != expected:
            raise ValueError(f"{stream}: registry lists {actual} signals, expected {expected}")
    if len(SIGNAL_TO_STREAM) != TOTAL_SIGNALS:
        raise ValueError(f"Registry has {len(SIGNAL_TO_STREAM)} distinct signals, "
                         f"expected {TOTAL_SIGNALS}")

    columns_per_signal: Dict[str, int] = {}
    for signal in column_to_signal.values():
        columns_per_signal[signal] = columns_per_signal.get(signal, 0) + 1

    for signal in SIGNAL_TO_STREAM:
        expected_columns = 1 if signal in SINGLE_VALUE_SIGNALS else len(AGGREGATE_SUFFIXES)
        actual_columns = columns_per_signal.get(signal, 0)
        if actual_columns != expected_columns:
            raise ValueError(f"{signal}: bundle has {actual_columns} columns, "
                             f"expected {expected_columns}")


def roll_up_to_signals(values_by_column: Mapping[str, float],
                       column_to_signal: Mapping[str, str]) -> Dict[str, float]:
    """Add up per-column values into one value per signal."""
    totals: Dict[str, float] = {}
    for column, value in values_by_column.items():
        if column not in column_to_signal:
            raise KeyError(f"Column {column!r} is not in the column-to-signal map")
        signal = column_to_signal[column]
        totals[signal] = totals.get(signal, 0.0) + float(value)
    return totals
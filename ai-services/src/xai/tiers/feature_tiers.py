"""
Tier classification for domain-aware counterfactual and explanation algorithm

  LOCKED       -> excluded from the search space entirely (cost = infinity).
                  Covers three distinct reasons, tracked separately so the
                  dissertation can justify each: immutable, exogenous
                  or outcome-reflective (see `reason` field).
  CLINICIAN    -> patient-mediated only through a clinician decision.
                  cost = survey-derived weight x GINA step-ladder multiplier.
  PATIENT      -> directly patient-actionable within hours.
                  cost = survey-derived weight (lowest baseline band).

Feature names match schema.py exactly (raw/current-value C1 contract,
model_version geneair_c01_render_v2_traditional_trend). A tier applies to the whole signal,
i.e. all five of its columns (_last, _mean, _slope, _delta, _trend_sign),
because the counterfactual and bootstrap edit raw readings, not columns.
"""

from dataclasses import dataclass
from enum import Enum
from config.signal_registry import SIGNAL_TO_STREAM

class Tier(Enum):
  LOCKED = "locked"          # exclude, cost = infinity
  CLINICIAN = "clinician"    # clinician mediated
  PATIENT = "patient"        # patient actionable


class Stream(Enum):
  IOT = "IoT"
  CLINICAL = "Clinical"
  MEDICATION = "Medication"
  STATIC = "Static"

@dataclass(frozen=True)
class FeatureTier:
  name: str
  stream: Stream
  tier: Tier
  reason: str
  cost_band: float | None = None
  excluded: bool = False

FEATURE_TIERS: dict[str, FeatureTier] = {

  #-------------------------Static----------------------------------------
  "static__age_diagnosed_range": FeatureTier(
    "static__age_diagnosed_range", Stream.STATIC, Tier.LOCKED,
    reason="immutable — historical fact", excluded=True
  ),
  "static__pack_years": FeatureTier(
    "static__pack_years", Stream.STATIC, Tier.LOCKED,
    reason="immutable — cumulative historical exposure", excluded=True
  ),
  "static__max_pef_expected": FeatureTier(
    "static__max_pef_expected", Stream.STATIC, Tier.LOCKED,
    reason="immutable — predicted reference constant, not a lever", excluded=True
  ),
  "static__pef_best": FeatureTier(
    "static__pef_best", Stream.STATIC, Tier.LOCKED,
    reason="immutable — personal-best reference value", excluded=True
  ),
  "static__bmi_range": FeatureTier(
    "static__bmi_range", Stream.STATIC, Tier.LOCKED,
    reason="not modifiable within 3-day prediction horizon", excluded=True
  ),
  "static__severity": FeatureTier(
    "static__severity", Stream.STATIC, Tier.CLINICIAN,
    reason="GINA severity/step classification - clinician assigned", cost_band=0.8
  ),

  #-------------------------IoT: smartwatch----------------------------------------------
  "watch__steps_value": FeatureTier(
    "watch__steps_value", Stream.IOT, Tier.PATIENT,
    reason="activity level, directly controllable", cost_band=0.2
  ),
  "watch__intensity_value": FeatureTier(
    "watch__intensity_value", Stream.IOT, Tier.PATIENT,
    reason="activity intensity, directly controllable", cost_band=0.25
  ),
  "watch__hr_value": FeatureTier(
    "watch__hr_value", Stream.IOT, Tier.LOCKED,
    reason="outcome-reflective - physiological response, not a lever", excluded=True
  ),

  #-------------------------IoT: environment (weather subgroup, exogenous)----------------------------------
  "env__temperature": FeatureTier(
    "env__temperature", Stream.IOT, Tier.LOCKED,
    reason="exogenous - no avoidance behavior available", excluded=True
  ),
  "env__pressure": FeatureTier(
    "env__pressure", Stream.IOT, Tier.LOCKED,
    reason="exogenous - no avoidance behavior available", excluded=True
  ),
  "env__humidity": FeatureTier(
    "env__humidity", Stream.IOT, Tier.LOCKED,
    reason="exogenous - no avoidance behavior available", excluded=True
  ),
  "env__wind_speed": FeatureTier(
    "env__wind_speed", Stream.IOT, Tier.LOCKED,
    reason="exogenous - no avoidance behavior available", excluded=True
  ),

  #-------------------------IoT: environment (exposure avoidance)----------------------------------
  "env__aqi": FeatureTier(
    "env__aqi", Stream.IOT, Tier.PATIENT,
    reason="exposure-avoidance framing; needs narration translation", cost_band=0.6
  ),
  "env__co": FeatureTier(
    "env__co", Stream.IOT, Tier.PATIENT,
    reason="exposure-avoidance framing; needs narration translation", cost_band=0.6
  ),
  "env__no": FeatureTier(
    "env__no", Stream.IOT, Tier.PATIENT,
    reason="exposure-avoidance framing; needs narration translation", cost_band=0.6
  ),
  "env__no2": FeatureTier(
    "env__no2", Stream.IOT, Tier.PATIENT,
    reason="exposure-avoidance framing; needs narration translation", cost_band=0.6
  ),
  "env__o3": FeatureTier(
    "env__o3", Stream.IOT, Tier.PATIENT,
    reason="exposure-avoidance framing; needs narration translation", cost_band=0.6
  ),
  "env__so2": FeatureTier(
    "env__so2", Stream.IOT, Tier.PATIENT,
    reason="exposure-avoidance framing; needs narration translation", cost_band=0.6
  ),
  "env__pm2_5": FeatureTier(
    "env__pm2_5", Stream.IOT, Tier.PATIENT,
    reason="exposure-avoidance framing; needs narration translation", cost_band=0.6
  ),
  "env__pm10": FeatureTier(
    "env__pm10", Stream.IOT, Tier.PATIENT,
    reason="exposure-avoidance framing; needs narration translation", cost_band=0.6
  ),
  "env__nh3": FeatureTier(
    "env__nh3", Stream.IOT, Tier.PATIENT,
    reason="exposure-avoidance framing; needs narration translation", cost_band=0.6
  ),

  #-------------------------IoT: environment (weaker exposure-avoidance lever)----------------------------------
  "env__grass_pollen_ord": FeatureTier(
    "env__grass_pollen_ord", Stream.IOT, Tier.PATIENT,
    reason="exposure-avoidance framing, weaker lever than pollutants (harder to fully avoid); needs narration translation", cost_band=0.75
  ),
  "env__weed_pollen_ord": FeatureTier(
    "env__weed_pollen_ord", Stream.IOT, Tier.PATIENT,
    reason="exposure-avoidance framing, weaker lever than pollutants (harder to fully avoid); needs narration translation", cost_band=0.75
  ),
  "env__tree_pollen_ord": FeatureTier(
    "env__tree_pollen_ord", Stream.IOT, Tier.PATIENT,
    reason="exposure-avoidance framing, weaker lever than pollutants (harder to fully avoid); needs narration translation", cost_band=0.75
  ),

  #-------------------------Clinical----------------------------------------------------------------
  "peak__pef_max_mean": FeatureTier(
    "peak__pef_max_mean", Stream.CLINICAL, Tier.LOCKED,
    reason="outcome measurement, not a lever", excluded=True
  ),
  "peak__pef_max_min": FeatureTier(
    "peak__pef_max_min", Stream.CLINICAL, Tier.LOCKED,
    reason="outcome measurement, not a lever", excluded=True
  ),
  "peak__pef_max_max": FeatureTier(
    "peak__pef_max_max", Stream.CLINICAL, Tier.LOCKED,
    reason="outcome measurement, not a lever", excluded=True
  ),
  "peak__pefs_mean": FeatureTier(
    "peak__pefs_mean", Stream.CLINICAL, Tier.LOCKED,
    reason="outcome measurement, not a lever", excluded=True
  ),
  "peak__peakflow_sessions": FeatureTier(
    "peak__peakflow_sessions", Stream.CLINICAL, Tier.LOCKED,
    reason="measurement metadata", excluded=True
  ),
  "peak__pef_expected_ratio": FeatureTier(
    "peak__pef_expected_ratio", Stream.CLINICAL, Tier.LOCKED,
    reason="outcome measurement, not a lever", excluded=True
  ),
  "peak__pef_best_ratio": FeatureTier(
    "peak__pef_best_ratio", Stream.CLINICAL, Tier.LOCKED,
    reason="outcome measurement, not a lever", excluded=True
  ),
  "sym__daily_night_symp": FeatureTier(
    "sym__daily_night_symp", Stream.CLINICAL, Tier.LOCKED,
    reason="symptom manifestation, not a lever", excluded=True
  ),
  "sym__daily_day_symp": FeatureTier(
    "sym__daily_day_symp", Stream.CLINICAL, Tier.LOCKED,
    reason="symptom manifestation, not a lever", excluded=True
  ),
  "sym__daily_limit_activity": FeatureTier(
    "sym__daily_limit_activity", Stream.CLINICAL, Tier.LOCKED,
    reason="symptom manifestation, not a lever", excluded=True
  ),
  "sym__daily_symptom_score": FeatureTier(
    "sym__daily_symptom_score", Stream.CLINICAL, Tier.LOCKED,
    reason="symptom manifestation, not a lever", excluded=True
  ),
  "sym__daily_trigger_count": FeatureTier(
    "sym__daily_trigger_count", Stream.CLINICAL, Tier.LOCKED,
    reason="symptom manifestation, not a lever - revisit if this field "
            "turns out to mean reported avoidable triggers rather than "
            "trigger exposure count", excluded=True
  ),

  #-------------------------Medication------------------------------------------------------------
  "med__daily_prev_inhaler": FeatureTier(
    "med__daily_prev_inhaler", Stream.MEDICATION, Tier.CLINICIAN,
    reason="preventer adherence to a clinician-set regimen", cost_band=0.65
  ),
  "med__daily_relief_inhaler": FeatureTier(
    "med__daily_relief_inhaler", Stream.MEDICATION, Tier.CLINICIAN,
    reason="reliever use — high use is itself a risk signal, must route "
            "through clinician-mediated cost, not a direct patient dial", cost_band=0.85
  ),
  "inh__inhaler_events": FeatureTier(
    "inh__inhaler_events", Stream.MEDICATION, Tier.CLINICIAN,
    reason="smart inhaler telemetry, regimen-driven", cost_band=0.7
  ),
  "inh__inhaler_types": FeatureTier(
    "inh__inhaler_types", Stream.MEDICATION, Tier.CLINICIAN,
    reason="smart inhaler telemetry (distinct device count), regimen-driven", cost_band=0.7
  ),
  "med__n_inhalers": FeatureTier(
    "med__n_inhalers", Stream.MEDICATION, Tier.CLINICIAN,
    reason="reflects prescribed regimen count", cost_band=0.7
  ),

}

def get_cost_weight(feature_name: str) -> float:
    ft = FEATURE_TIERS[feature_name]
    if ft.excluded or ft.cost_band is None:
        raise ValueError(f"{feature_name} is not a valid search target (Tier LOCKED)")
    return ft.cost_band

def check_tier_coverage() -> None:
    missing = sorted(set(SIGNAL_TO_STREAM) - set(FEATURE_TIERS))
    unknown = sorted(set(FEATURE_TIERS) - set(SIGNAL_TO_STREAM))
    if missing or unknown:
        raise ValueError(f"Tier coverage mismatch. Missing tiers: {missing}; "
                         f"tiers for unknown signals: {unknown}")
    for key, ft in FEATURE_TIERS.items():
        if ft.name != key:
            raise ValueError(f"{key}: name field is {ft.name!r}")
        if ft.stream.value != SIGNAL_TO_STREAM[key]:
            raise ValueError(f"{key}: tier says stream {ft.stream.value!r}, "
                             f"registry says {SIGNAL_TO_STREAM[key]!r}")
        if not ft.excluded and ft.cost_band is None:
            raise ValueError(f"{key}: actionable signal has no cost band")

check_tier_coverage()
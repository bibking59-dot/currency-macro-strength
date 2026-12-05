
import numpy as np
import pandas as pd


CURRENCIES = [
    "USD", "EUR", "GBP", "JPY",
    "CHF", "CAD", "AUD", "NZD"
]

WEIGHTS = {
    "monetary_policy": 0.20,
    "rate_expectations": 0.20,
    "inflation": 0.15,
    "growth": 0.15,
    "employment": 0.15,
    "capital_flows": 0.15
}


def robust_zscore(series, window=60):
    """Normalize observations using rolling median and MAD."""
    median = series.rolling(
        window=window, min_periods=20
    ).median()

    mad = series.rolling(
        window=window, min_periods=20
    ).apply(
        lambda x: np.median(np.abs(x - np.median(x))),
        raw=True
    )

    denominator = 1.4826 * mad
    return ((series - median) / denominator.replace(0, np.nan)).clip(-3, 3)


def normalize_score(zscore):
    """Convert standardized readings to a 0-100 score."""
    return 50 + (zscore / 3) * 50


def calculate_currency_score(factors):
    """
    Calculate a weighted currency macro-strength score.

    factors: dictionary containing six normalized category scores.
    """
    if not all(name in factors for name in WEIGHTS):
        raise ValueError("All six factor scores are required.")

    if any(pd.isna(factors[name]) for name in WEIGHTS):
        raise ValueError("Missing factor data; refusing to invent a score.")

    score = sum(
        factors[name] * weight
        for name, weight in WEIGHTS.items()
    )

    return float(np.clip(score, 0, 100))


def calculate_pair_difference(base_score, quote_score):
    """Positive favors the base currency; negative favors quote."""
    return base_score - quote_score

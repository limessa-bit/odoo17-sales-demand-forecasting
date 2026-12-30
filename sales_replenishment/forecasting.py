"""Pure demand-forecast calculations shared by the Odoo model and tests."""

from math import sqrt
from statistics import pstdev


FORECAST_METHODS = ("sma", "wma", "ses")
WMA_WEIGHTS = (0.20, 0.30, 0.50)
SES_ALPHA = 0.40
SERVICE_LEVEL_Z = 1.65


def forecast_demand(series, method):
    """Return a one-period-ahead forecast from chronological monthly demand."""
    if not series:
        return 0.0
    if method == "sma":
        window = series[-3:]
        return sum(window) / len(window)
    if method == "wma":
        window = series[-3:]
        weights = WMA_WEIGHTS[-len(window):]
        return sum(value * weight for value, weight in zip(window, weights)) / sum(weights)
    if method == "ses":
        smoothed = series[0]
        for actual in series[1:]:
            smoothed = SES_ALPHA * actual + (1 - SES_ALPHA) * smoothed
        return smoothed
    raise ValueError("Unknown forecast method: %s" % method)


def backtest_demand(series, method):
    """Score rolling one-month-ahead forecasts on shared target periods."""
    errors = []
    squared_errors = []
    actuals = []
    for target_index in range(3, len(series)):
        actual = series[target_index]
        predicted = forecast_demand(series[:target_index], method)
        error = abs(predicted - actual)
        actuals.append(actual)
        errors.append(error)
        squared_errors.append((predicted - actual) ** 2)
    if not actuals:
        return {"mae": 0.0, "rmse": 0.0, "wape": 0.0, "periods": 0}
    denominator = sum(abs(value) for value in actuals)
    return {
        "mae": sum(errors) / len(errors),
        "rmse": sqrt(sum(squared_errors) / len(squared_errors)),
        "wape": (100.0 * sum(errors) / denominator) if denominator else 0.0,
        "periods": len(actuals),
    }


def calculate_stock_recommendation(
    forecast_qty, demand_history, lead_time_days, review_period_days, projected_stock
):
    """Return safety stock, target stock, and the non-negative replenishment gap."""
    if lead_time_days < 0 or review_period_days < 0:
        raise ValueError("Lead time and review period cannot be negative.")
    demand_std = pstdev(demand_history) if len(demand_history) > 1 else 0.0
    safety_stock = SERVICE_LEVEL_Z * demand_std * sqrt(lead_time_days / 30.0)
    target_stock = (
        forecast_qty * (lead_time_days + review_period_days) / 30.0 + safety_stock
    )
    return {
        "safety_stock": safety_stock,
        "target_stock": target_stock,
        "suggested_qty": max(0.0, target_stock - projected_stock),
    }

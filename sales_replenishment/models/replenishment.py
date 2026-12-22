# -*- coding: utf-8 -*-
"""Sales-history forecasts and inventory replenishment advice."""

from datetime import datetime, time
from math import sqrt
from statistics import pstdev

from dateutil.relativedelta import relativedelta

from odoo import Command, api, fields, models


FORECAST_METHODS = ("sma", "wma", "ses")
WMA_WEIGHTS = (0.20, 0.30, 0.50)
SES_ALPHA = 0.40
SERVICE_LEVEL_Z = 1.65


def _forecast(series, method):
    """Return a one-period-ahead forecast from a chronological demand series."""
    if not series:
        return 0.0
    if method == "sma":
        window = series[-3:]
        return sum(window) / len(window)
    if method == "wma":
        window = series[-3:]
        weights = WMA_WEIGHTS[-len(window):]
        denominator = sum(weights)
        return sum(value * weight for value, weight in zip(window, weights)) / denominator
    if method == "ses":
        smoothed = series[0]
        for actual in series[1:]:
            smoothed = SES_ALPHA * actual + (1 - SES_ALPHA) * smoothed
        return smoothed
    raise ValueError("Unknown forecast method: %s" % method)


def _backtest(series, method):
    """Score rolling one-month-ahead forecasts on the same target periods."""
    errors = []
    squared_errors = []
    actuals = []
    for target_index in range(3, len(series)):
        actual = series[target_index]
        predicted = _forecast(series[:target_index], method)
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


class ReplenishmentPlannerWizard(models.TransientModel):
    _name = "mtie.replenishment.wizard"
    _description = "Sales and Inventory Replenishment Planner"

    company_id = fields.Many2one(
        "res.company", required=True, default=lambda self: self.env.company
    )
    history_months = fields.Integer(default=6, required=True)
    lead_time_days = fields.Float(default=15.0, required=True)
    review_period_days = fields.Float(default=30.0, required=True)
    forecast_method = fields.Selection(
        [
            ("sma", "Simple Moving Average (SMA)"),
            ("wma", "Weighted Moving Average (WMA)"),
            ("ses", "Simple Exponential Smoothing (SES)"),
        ],
        required=True,
        default="wma",
    )
    period_start = fields.Date(compute="_compute_periods")
    period_end = fields.Date(compute="_compute_periods")
    forecast_month = fields.Date(compute="_compute_periods")
    line_ids = fields.One2many("mtie.replenishment.line", "wizard_id")

    @api.depends("history_months")
    def _compute_periods(self):
        today = fields.Date.context_today(self)
        month_start = today.replace(day=1)
        for wizard in self:
            months = max(3, wizard.history_months or 6)
            wizard.period_start = month_start - relativedelta(months=months)
            wizard.period_end = month_start - relativedelta(days=1)
            wizard.forecast_month = month_start

    @api.model_create_multi
    def create(self, vals_list):
        wizards = super().create(vals_list)
        for wizard in wizards:
            wizard._refresh_lines()
        return wizards

    def _monthly_sales(self):
        self.ensure_one()
        month_start = fields.Date.context_today(self).replace(day=1)
        count = max(3, min(self.history_months or 6, 24))
        first_month = month_start - relativedelta(months=count)
        end_month = month_start
        start_dt = fields.Datetime.to_string(datetime.combine(first_month, time.min))
        end_dt = fields.Datetime.to_string(datetime.combine(end_month, time.min))
        sale_lines = self.env["sale.order.line"].search(
            [
                ("order_id.company_id", "=", self.company_id.id),
                ("order_id.state", "in", ("sale", "done")),
                ("order_id.date_order", ">=", start_dt),
                ("order_id.date_order", "<", end_dt),
                ("qty_delivered", ">", 0),
                ("display_type", "=", False),
            ]
        )
        monthly = {}
        for line in sale_lines:
            product = line.product_id
            order_date = fields.Datetime.to_datetime(line.order_id.date_order).date()
            period = order_date.replace(day=1)
            index = (period.year - first_month.year) * 12 + period.month - first_month.month
            if index < 0 or index >= count:
                continue
            series = monthly.setdefault(product.id, [0.0] * count)
            quantity = line.product_uom._compute_quantity(
                line.qty_delivered, product.uom_id
            )
            series[index] += quantity
        products = self.env["product.product"].browse(monthly.keys())
        products = products.with_company(self.company_id).sorted(
            key=lambda product: product.display_name
        )
        return first_month, count, [(product, monthly[product.id]) for product in products]

    def _refresh_lines(self):
        for wizard in self:
            if wizard.history_months < 3:
                raise ValueError("Choose a history window of at least three months.")
            _first_month, _count, product_series = wizard._monthly_sales()
            commands = [Command.clear()]
            for product, series in product_series:
                recent_history = ([0.0] * max(0, 6 - len(series)) + series[-6:])[-6:]
                method_scores = {
                    method: _backtest(series, method) for method in FORECAST_METHODS
                }
                forecast_values = {
                    method: _forecast(series, method) for method in FORECAST_METHODS
                }
                selected = wizard.forecast_method
                selected_score = method_scores[selected]
                forecast_qty = forecast_values[selected]
                stock_product = product.with_company(wizard.company_id)
                projected_stock = stock_product.virtual_available
                average_daily = sum(series) / max(1, wizard.history_months * 30.0)
                sigma = pstdev(series) if len(series) > 1 else 0.0
                safety_stock = SERVICE_LEVEL_Z * sigma * sqrt(
                    max(0.0, wizard.lead_time_days) / 30.0
                )
                target_stock = (
                    forecast_qty
                    * (wizard.lead_time_days + wizard.review_period_days)
                    / 30.0
                    + safety_stock
                )
                commands.append(
                    Command.create(
                        {
                            "product_id": product.id,
                            "month_6": recent_history[0],
                            "month_5": recent_history[1],
                            "month_4": recent_history[2],
                            "month_3": recent_history[3],
                            "month_2": recent_history[4],
                            "month_1": recent_history[5],
                            "sma_forecast": forecast_values["sma"],
                            "wma_forecast": forecast_values["wma"],
                            "ses_forecast": forecast_values["ses"],
                            "sma_wape": method_scores["sma"]["wape"],
                            "wma_wape": method_scores["wma"]["wape"],
                            "ses_wape": method_scores["ses"]["wape"],
                            "forecast_method": selected,
                            "forecast_qty": forecast_qty,
                            "mae": selected_score["mae"],
                            "rmse": selected_score["rmse"],
                            "wape": selected_score["wape"],
                            "backtest_periods": selected_score["periods"],
                            "average_daily_demand": average_daily,
                            "projected_stock": projected_stock,
                            "safety_stock": safety_stock,
                            "target_stock": target_stock,
                            "suggested_qty": max(0.0, target_stock - projected_stock),
                        }
                    )
                )
            wizard.line_ids = commands

    def action_refresh(self):
        self._refresh_lines()
        return {"type": "ir.actions.client", "tag": "reload"}

    @api.model
    def action_open_wizard(self):
        wizard = self.create({"company_id": self.env.company.id})
        return {
            "type": "ir.actions.act_window",
            "name": "Sales and Inventory Replenishment Planner",
            "res_model": "mtie.replenishment.wizard",
            "res_id": wizard.id,
            "view_mode": "form",
            "views": [(self.env.ref("sales_replenishment.view_mtie_replenishment_wizard_form").id, "form")],
            "target": "current",
        }


class ReplenishmentPlannerLine(models.TransientModel):
    _name = "mtie.replenishment.line"
    _description = "Replenishment Planner Product Line"
    _order = "suggested_qty desc, product_id"

    wizard_id = fields.Many2one("mtie.replenishment.wizard", required=True, ondelete="cascade")
    product_id = fields.Many2one("product.product", required=True, readonly=True)
    month_6 = fields.Float(readonly=True, digits="Product Unit of Measure")
    month_5 = fields.Float(readonly=True, digits="Product Unit of Measure")
    month_4 = fields.Float(readonly=True, digits="Product Unit of Measure")
    month_3 = fields.Float(readonly=True, digits="Product Unit of Measure")
    month_2 = fields.Float(readonly=True, digits="Product Unit of Measure")
    month_1 = fields.Float(readonly=True, digits="Product Unit of Measure")
    sma_forecast = fields.Float(readonly=True, digits=(16, 2))
    wma_forecast = fields.Float(readonly=True, digits=(16, 2))
    ses_forecast = fields.Float(readonly=True, digits=(16, 2))
    sma_wape = fields.Float(readonly=True, digits=(16, 1))
    wma_wape = fields.Float(readonly=True, digits=(16, 1))
    ses_wape = fields.Float(readonly=True, digits=(16, 1))
    forecast_method = fields.Selection(
        [
            ("sma", "SMA"),
            ("wma", "WMA"),
            ("ses", "SES"),
        ],
        readonly=True,
    )
    forecast_qty = fields.Float(readonly=True, digits=(16, 2))
    mae = fields.Float(readonly=True, digits=(16, 2))
    rmse = fields.Float(readonly=True, digits=(16, 2))
    wape = fields.Float(readonly=True, digits=(16, 1))
    backtest_periods = fields.Integer(readonly=True)
    average_daily_demand = fields.Float(readonly=True, digits=(16, 3))
    projected_stock = fields.Float(readonly=True, digits="Product Unit of Measure")
    safety_stock = fields.Float(readonly=True, digits=(16, 2))
    target_stock = fields.Float(readonly=True, digits=(16, 2))
    suggested_qty = fields.Float(readonly=True, digits=(16, 2))


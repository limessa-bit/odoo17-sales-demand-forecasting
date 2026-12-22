# -*- coding: utf-8 -*-
"""Product demand forecasts, accuracy comparisons, and stock-gap advice."""

from collections import defaultdict
from datetime import datetime, time

import pytz
from dateutil.relativedelta import relativedelta

from odoo import Command, api, fields, models
from odoo.exceptions import AccessError


HISTORY_MONTHS = 6
WMA_WEIGHTS = (0.20, 0.30, 0.50)
SES_ALPHA = 0.50


class SalesPredictionWizard(models.TransientModel):
    _name = "sales.prediction.wizard"
    _description = "Sales Demand Forecast and Inventory Recommendation"

    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        default=lambda self: self.env.company,
    )
    forecast_method = fields.Selection(
        [
            ("ma", "Moving Average (MA)"),
            ("wma", "Weighted Moving Average (WMA)"),
            ("ses", "Simple Exponential Smoothing (SES)"),
        ],
        string="Forecast method",
        required=True,
        default="wma",
        help="Choose the method used for the forecast and stock-gap recommendation.",
    )
    history_period = fields.Char(string="Six-month history", readonly=True)
    forecast_period = fields.Char(string="Forecast month", readonly=True)
    line_ids = fields.One2many(
        "sales.prediction.line",
        "wizard_id",
        string="Product forecasts",
        readonly=True,
    )

    @api.model
    def default_get(self, fields_list):
        values = super().default_get(fields_list)
        company_id = values.get("company_id") or self.env.company.id
        forecast_data = self._get_forecast_data(company_id)
        values.update(
            {
                "history_period": forecast_data["history_period"],
                "forecast_period": forecast_data["forecast_period"],
                "line_ids": [
                    Command.create(line_values)
                    for line_values in forecast_data["lines"]
                ],
            }
        )
        return values

    def action_refresh(self):
        """Rebuild forecast rows from the latest confirmed sales and stock."""
        self.ensure_one()
        self._check_company_access(self.company_id)
        forecast_data = self._get_forecast_data(self.company_id.id)
        self.write(
            {
                "history_period": forecast_data["history_period"],
                "forecast_period": forecast_data["forecast_period"],
                "line_ids": [
                    Command.clear(),
                    *[
                        Command.create(line_values)
                        for line_values in forecast_data["lines"]
                    ],
                ],
            }
        )
        return {"type": "ir.actions.client", "tag": "reload"}

    def _get_forecast_data(self, company_id):
        """Return six complete months of demand, model metrics, and stock."""
        company = self.env["res.company"].browse(company_id).exists()
        self._check_company_access(company)

        today = fields.Date.context_today(self)
        current_month = today.replace(day=1)
        history_start = current_month - relativedelta(months=HISTORY_MONTHS)
        forecast_month = current_month + relativedelta(months=1)
        months = [
            history_start + relativedelta(months=offset)
            for offset in range(HISTORY_MONTHS)
        ]
        month_indexes = {month: index for index, month in enumerate(months)}

        sales_lines = self.env["sale.order.line"].search(
            [
                ("order_id.state", "in", ("sale", "done")),
                ("order_id.company_id", "=", company.id),
                ("order_id.date_order", ">=", self._utc_month_boundary(history_start)),
                ("order_id.date_order", "<", self._utc_month_boundary(current_month)),
                ("product_id", "!=", False),
                ("display_type", "=", False),
                ("product_uom_qty", ">", 0),
            ]
        )

        monthly_demand = defaultdict(lambda: [0.0] * HISTORY_MONTHS)
        products = {}
        for line in sales_lines:
            if not line.order_id.date_order or not line.product_uom:
                continue
            order_month = fields.Datetime.context_timestamp(
                self, line.order_id.date_order
            ).date().replace(day=1)
            month_index = month_indexes.get(order_month)
            if month_index is None:
                continue

            product = line.product_id
            quantity = line.product_uom._compute_quantity(
                line.product_uom_qty,
                product.uom_id,
                round=False,
            )
            monthly_demand[product.id][month_index] += quantity
            products[product.id] = product

        result_lines = []
        for product_id, quantities in sorted(
            monthly_demand.items(),
            key=lambda item: (products[item[0]].display_name or "").casefold(),
        ):
            product = products[product_id]
            company_product = product.with_company(company).with_context(
                allowed_company_ids=[company.id]
            )
            model_metrics = {
                method: self._backtest_metrics(quantities, method)
                for method in ("ma", "wma", "ses")
            }
            result_lines.append(
                {
                    "product_id": product_id,
                    "uom_id": product.uom_id.id,
                    "history_qty": self._history_label(months, quantities),
                    "ma_forecast_qty": self._forecast_for_method("ma", quantities),
                    "wma_forecast_qty": self._forecast_for_method("wma", quantities),
                    "ses_forecast_qty": self._forecast_for_method("ses", quantities),
                    "ma_mae": model_metrics["ma"]["mae"],
                    "ma_mape": model_metrics["ma"]["mape"],
                    "wma_mae": model_metrics["wma"]["mae"],
                    "wma_mape": model_metrics["wma"]["mape"],
                    "ses_mae": model_metrics["ses"]["mae"],
                    "ses_mape": model_metrics["ses"]["mape"],
                    "backtest_periods": model_metrics["wma"]["periods"],
                    "free_qty": company_product.free_qty,
                    "projected_qty": company_product.virtual_available,
                }
            )

        return {
            "history_period": "%s - %s"
            % (self._month_label(months[0]), self._month_label(months[-1])),
            "forecast_period": self._month_label(forecast_month),
            "lines": result_lines,
        }

    def _check_company_access(self, company):
        if not company or company not in self.env.companies:
            raise AccessError("You cannot read sales or stock for this company.")

    def _utc_month_boundary(self, month_start):
        """Convert a user's local month boundary to Odoo's naive UTC value."""
        timezone = pytz.timezone(self.env.user.tz or "UTC")
        local_boundary = timezone.localize(
            datetime.combine(month_start, time.min),
            is_dst=False,
        )
        return local_boundary.astimezone(pytz.UTC).replace(tzinfo=None)

    @staticmethod
    def _month_label(month_start):
        return month_start.strftime("%b %Y")

    @staticmethod
    def _history_label(months, quantities):
        parts = [
            "%s: %s" % (SalesPredictionWizard._month_label(month), "%.2f" % quantity)
            for month, quantity in zip(months, quantities)
        ]
        return "; ".join(parts)

    @staticmethod
    def _moving_average(quantities):
        """Average the latest three complete months."""
        if len(quantities) < len(WMA_WEIGHTS):
            return 0.0
        return max(0.0, sum(quantities[-3:]) / 3.0)

    @staticmethod
    def _weighted_moving_average(quantities):
        """Weight the oldest, middle, and latest month by 20%, 30%, 50%."""
        if len(quantities) < len(WMA_WEIGHTS):
            return 0.0
        estimate = sum(
            value * weight
            for value, weight in zip(quantities[-3:], WMA_WEIGHTS)
        )
        return max(0.0, estimate)

    @staticmethod
    def _simple_exponential_smoothing(quantities):
        """Return the next level using SES with fixed alpha = 0.50."""
        if not quantities:
            return 0.0
        level = quantities[0]
        for actual in quantities[1:]:
            level = SES_ALPHA * actual + (1.0 - SES_ALPHA) * level
        return max(0.0, level)

    @classmethod
    def _forecast_for_method(cls, method, quantities):
        if method == "ma":
            return cls._moving_average(quantities)
        if method == "wma":
            return cls._weighted_moving_average(quantities)
        return cls._simple_exponential_smoothing(quantities)

    @classmethod
    def _backtest_metrics(cls, quantities, method):
        """Evaluate each method on the same available one-month-ahead periods."""
        absolute_errors = []
        percentage_errors = []
        for target_index in range(len(WMA_WEIGHTS), len(quantities)):
            history = quantities[:target_index]
            predicted = cls._forecast_for_method(method, history)
            actual = max(0.0, quantities[target_index])
            error = abs(actual - predicted)
            absolute_errors.append(error)
            if actual > 0.0:
                percentage_errors.append(100.0 * error / actual)

        mae = sum(absolute_errors) / len(absolute_errors) if absolute_errors else None
        mape = (
            "%.1f%%" % (sum(percentage_errors) / len(percentage_errors))
            if percentage_errors
            else "N/A"
        )
        return {
            "mae": "%.2f" % mae if mae is not None else "N/A",
            "mape": mape,
            "periods": len(absolute_errors),
        }


class SalesPredictionLine(models.TransientModel):
    _name = "sales.prediction.line"
    _description = "Product Demand Forecast Line"
    _order = "product_id"

    wizard_id = fields.Many2one(
        "sales.prediction.wizard",
        required=True,
        ondelete="cascade",
    )
    product_id = fields.Many2one("product.product", string="Product", readonly=True)
    uom_id = fields.Many2one("uom.uom", string="Unit", readonly=True)
    history_qty = fields.Char(string="Six-month demand history", readonly=True)
    ma_forecast_qty = fields.Float(string="MA forecast", readonly=True)
    wma_forecast_qty = fields.Float(string="WMA forecast", readonly=True)
    ses_forecast_qty = fields.Float(string="SES forecast", readonly=True)
    ma_mae = fields.Char(string="MA MAE", readonly=True)
    ma_mape = fields.Char(string="MA MAPE", readonly=True)
    wma_mae = fields.Char(string="WMA MAE", readonly=True)
    wma_mape = fields.Char(string="WMA MAPE", readonly=True)
    ses_mae = fields.Char(string="SES MAE", readonly=True)
    ses_mape = fields.Char(string="SES MAPE", readonly=True)
    backtest_periods = fields.Integer(string="Backtest periods", readonly=True)
    free_qty = fields.Float(string="Available stock", readonly=True)
    projected_qty = fields.Float(string="Projected stock", readonly=True)
    forecast_qty = fields.Float(
        string="Selected forecast",
        compute="_compute_selected_forecast",
        readonly=True,
        help="Next-month demand estimate from the method selected above.",
    )
    forecast_mae = fields.Char(
        string="Selected MAE",
        compute="_compute_selected_forecast",
        readonly=True,
    )
    forecast_mape = fields.Char(
        string="Selected MAPE",
        compute="_compute_selected_forecast",
        readonly=True,
    )
    recommended_replenishment_qty = fields.Float(
        string="Recommended replenishment",
        compute="_compute_selected_forecast",
        readonly=True,
        help="Positive gap between the selected forecast and projected stock. Review before ordering.",
    )

    @api.depends(
        "wizard_id.forecast_method",
        "ma_forecast_qty",
        "wma_forecast_qty",
        "ses_forecast_qty",
        "ma_mae",
        "ma_mape",
        "wma_mae",
        "wma_mape",
        "ses_mae",
        "ses_mape",
        "projected_qty",
    )
    def _compute_selected_forecast(self):
        for line in self:
            method = line.wizard_id.forecast_method or "wma"
            line.forecast_qty = getattr(line, "%s_forecast_qty" % method)
            line.forecast_mae = getattr(line, "%s_mae" % method)
            line.forecast_mape = getattr(line, "%s_mape" % method)
            line.recommended_replenishment_qty = max(
                0.0, line.forecast_qty - line.projected_qty
            )


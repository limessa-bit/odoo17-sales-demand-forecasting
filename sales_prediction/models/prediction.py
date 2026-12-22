# -*- coding: utf-8 -*-
"""Product demand forecast and rolling historical validation."""

from collections import defaultdict
from datetime import datetime, time

import pytz
from dateutil.relativedelta import relativedelta

from odoo import Command, api, fields, models
from odoo.exceptions import AccessError


HISTORY_MONTHS = 6
WEIGHTS = (0.20, 0.30, 0.50)


class SalesPredictionWizard(models.TransientModel):
    _name = "sales.prediction.wizard"
    _description = "Sales Demand Forecast"

    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        default=lambda self: self.env.company,
    )
    history_period = fields.Char(string="History window", readonly=True)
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
        """Rebuild forecast rows using the latest confirmed sales."""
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
        """Return six complete months of demand and a next-month forecast."""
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

        lines = self.env["sale.order.line"].search(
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
        for line in lines:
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
            recent = quantities[-3:]
            forecast = self._weighted_moving_average(recent)
            result_lines.append(
                {
                    "product_id": product_id,
                    "uom_id": products[product_id].uom_id.id,
                    "two_months_ago_qty": quantities[-3],
                    "previous_month_qty": quantities[-2],
                    "last_month_qty": quantities[-1],
                    "forecast_qty": forecast,
                    "backtest_wape": self._backtest_wape_label(quantities),
                    "backtest_periods": max(0, len(quantities) - len(WEIGHTS)),
                }
            )

        return {
            "history_period": "%s - %s"
            % (
                self._month_label(months[0]),
                self._month_label(months[-1]),
            ),
            "forecast_period": self._month_label(forecast_month),
            "lines": result_lines,
        }

    def _check_company_access(self, company):
        if not company or company not in self.env.companies:
            raise AccessError("You cannot read sales for this company.")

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
        return month_start.strftime("%B %Y")

    @staticmethod
    def _weighted_moving_average(quantities):
        """Weight the oldest, middle, and latest month by 20%, 30%, and 50%."""
        if len(quantities) != len(WEIGHTS):
            return 0.0
        estimate = sum(value * weight for value, weight in zip(quantities, WEIGHTS))
        return max(0.0, estimate)

    @classmethod
    def _backtest_wape_label(cls, quantities):
        """Format WAPE from each available 3-month one-step forecast."""
        absolute_errors = 0.0
        actual_total = 0.0
        for target_index in range(len(WEIGHTS), len(quantities)):
            predicted = cls._weighted_moving_average(
                quantities[target_index - len(WEIGHTS) : target_index]
            )
            actual = max(0.0, quantities[target_index])
            absolute_errors += abs(actual - predicted)
            actual_total += actual
        if actual_total <= 0.0:
            return "N/A"
        return "%.1f%%" % (100.0 * absolute_errors / actual_total)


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
    two_months_ago_qty = fields.Float(string="2 months ago", readonly=True)
    previous_month_qty = fields.Float(string="Previous month", readonly=True)
    last_month_qty = fields.Float(string="Last complete month", readonly=True)
    forecast_qty = fields.Float(
        string="Forecast quantity",
        readonly=True,
        help="Weighted moving average: 20% / 30% / 50%, oldest to latest month.",
    )
    backtest_wape = fields.Char(
        string="Backtest WAPE",
        readonly=True,
        help="Weighted absolute percentage error over available rolling forecasts.",
    )
    backtest_periods = fields.Integer(string="Backtest periods", readonly=True)

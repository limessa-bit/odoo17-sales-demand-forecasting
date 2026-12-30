# Validation Notes

## Seed data

The Odoo shell script creates two synthetic customers, three stockable products, six monthly Sales orders, and completed outgoing deliveries. Initial stock equals the six-month demand plus the intended closing stock, so all historical deliveries finish and the planner has a small current balance to review.

The script is safe to re-run after all six deliveries complete. If a partial sample already exists, it stops and explains the recovery requirement instead of creating duplicate orders.

## Numeric check — Pump Cartridge

Chronological delivered quantities: `12, 14, 13, 17, 18, 20`.

```text
WMA next-month forecast = 0.20 × 17 + 0.30 × 18 + 0.50 × 20 = 18.80
WMA backtest actuals     = 17, 18, 20
WMA absolute errors      = 3.90, 2.80, 3.30
WMA MAE                  = 3.33 units
WMA RMSE                 = 3.36 units
WMA WAPE                 = (3.90 + 2.80 + 3.30) / (17 + 18 + 20) × 100 = 18.2%
```

The seed leaves 6 units in projected stock. With 15 days of lead time and a 30-day review period, safety stock is about 3.35 units, target stock is about 31.55 units, and the suggested replenishment is about 25.55 units.

## Cross-checks

- The source is an Odoo 17 add-on with explicit `sale` and `stock` dependencies.
- The screen reads confirmed `sale.order` lines only when their delivered quantities are positive.
- Demand is grouped by `sale.order.date_order`, uses completed calendar months, and excludes the current partial month.
- Forecast methods share the same three rolling backtest targets.
- Replenishment is calculated from projected stock and the selected forecast; no procurement order is created.

## Previously recorded live Odoo 17 run

The repository records an add-on install and forecast run in the clean Odoo 17 Community demo database `mtie_replenishment_demo_20261222`. The seed script created six confirmed Sales orders with completed outgoing deliveries, three stockable products, and two fictional customers. The menu action opened the planner and returned three product lines. This review did not independently open or rerun that database; the results below are prior-session-reported values.

| Product | WMA | WAPE | Projected stock | Suggested replenishment |
| --- | ---: | ---: | ---: | ---: |
| Pump Cartridge | 18.80 | 18.2% | 6.00 | 25.55 |
| Filter Pack | 23.20 | 12.1% | 10.00 | 27.61 |
| Valve Kit | 12.40 | 18.9% | 4.00 | 17.64 |

The recorded values match the numeric calculations above. Reproduce them in the dedicated demo database during the narrated recording so the instructor can see the live Odoo interface.

## Checks run during this review

The framework-independent suite passed 9 tests covering forecast methods, rolling backtests, replenishment-policy calculations, seeded product values, and BPMN structure. The Python BPMN XML/structure checker reported 2 processes, 2 participants, 21 nodes, 22 sequence flows, and 3 message flows. Python syntax parsing passed for 8 files, and XML parsing passed for the BPMN and Odoo view files. `git diff --check` passed.

No BPMN 2.0 schema validator or BPMN editor was available in this review, so schema and rendered-layout validation remain unverified. The Odoo 17 add-on was not installed or rerun in this review; only the prior-session-reported run above is documented.


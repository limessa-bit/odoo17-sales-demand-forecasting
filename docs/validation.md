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
- The screen reads confirmed Sales orders only when their delivered quantities are positive.
- Demand history uses completed calendar months, excluding the current partial month.
- Forecast methods share the same three rolling backtest targets.
- Replenishment is calculated from projected stock and the selected forecast; no procurement order is created.

## Live Odoo 17 verification

The addon was installed in a clean Odoo 17 Community demo database. The seed script created six confirmed Sales orders with completed outgoing deliveries, three stockable products, and two fictional customers. The menu action opened the planner and returned three product lines.

| Product | WMA | WAPE | Projected stock | Suggested replenishment |
| --- | ---: | ---: | ---: | ---: |
| Pump Cartridge | 18.80 | 18.2% | 6.00 | 25.55 |
| Filter Pack | 23.20 | 12.1% | 10.00 | 27.61 |
| Valve Kit | 12.40 | 18.9% | 4.00 | 17.64 |

These live values match the numeric checks above.


# Starter Code Review — Imported Odoo Add-on

## Source and status

The `sales_prediction` folder, security CSV, XML view, seed script, Windows config example, and demo script were imported from the user's supplied project archive into this repository as a starting baseline.

This is an initial code review, not a claim that the add-on has already been installed or tested in the local Odoo database.

## What the baseline does

- Declares an Odoo 17 module named **Sales Demand Forecast**.
- Depends on `sale` and adds a wizard under **Sales → Reporting → Demand Forecast**.
- Reads confirmed/completed sales order lines for the selected company.
- Aggregates positive product quantities for six complete months.
- Converts quantities to each product's default unit of measure.
- Produces a next-month WMA using weights 20%, 30%, and 50% from oldest to latest month.
- Reports rolling one-step WAPE for the available history.

## Gaps to address before final validation

1. **Inventory integration is not implemented in the baseline.** The manifest depends on `sale`, and the model does not yet query stock quantities or show stock gap/replenishment recommendations.
2. **Only WMA is implemented.** MA and ES, and model selection between methods, remain to be developed if retained in the BPMN target process.
3. **The BPMN is a target process design.** Activities such as purchasing/manufacturing and actual replenishment execution must be aligned with the features we implement in Odoo.
4. **Local installation is not yet confirmed.** The add-on still needs to be installed and tested in the user's local Odoo 17 assignment database.

## Seed data

The seed script was adapted to the chosen illustrative beverage scenario:

- MTIE Demo Orange Juice 1L
- MTIE Demo Apple Juice 1L
- MTIE Demo Lemon Juice 1L

It creates two synthetic demo customers and six monthly confirmed sales orders. Do not run the script in a personal/production database; use only the dedicated assignment database.

## Next development sequence

1. Finish Odoo database creation and install Sales and Inventory.
2. Copy `sales_prediction` into the configured custom add-ons directory.
3. Update Apps List and install the add-on.
4. Confirm the starter WMA forecast screen works.
5. Add Inventory quantities and replenishment indicators.
6. Add MA and ES, backtest each method consistently, and compare accuracy.
7. Update BPMN and demo script to match the final implemented behavior.

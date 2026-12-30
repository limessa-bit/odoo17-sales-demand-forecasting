"""Framework-independent checks for the add-on's forecast calculations."""

import ast
import importlib.util
import math
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_module(module_name, path):
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


forecasting = load_module(
    "sales_replenishment_forecasting", ROOT / "sales_replenishment" / "forecasting.py"
)
validator = load_module("bpmn_structural_validator", ROOT / "scripts" / "validate_bpmn.py")


def seeded_products():
    path = ROOT / "scripts" / "seed_replenishment_history.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "product_specs"
            for target in node.targets
        ):
            return ast.literal_eval(node.value)
    raise AssertionError("product_specs was not found in the seed script")


class ForecastMathTests(unittest.TestCase):
    def test_methods_use_the_documented_recent_history(self):
        series = [12, 14, 13, 17, 18, 20]
        self.assertAlmostEqual(forecasting.forecast_demand(series, "sma"), 55 / 3)
        self.assertAlmostEqual(forecasting.forecast_demand(series, "wma"), 18.8)
        self.assertAlmostEqual(forecasting.forecast_demand([10, 20], "ses"), 14.0)

    def test_pump_cartridge_backtest_matches_readme_example(self):
        result = forecasting.backtest_demand([12, 14, 13, 17, 18, 20], "wma")
        self.assertEqual(result["periods"], 3)
        self.assertAlmostEqual(result["mae"], 10 / 3, places=8)
        self.assertAlmostEqual(result["rmse"], math.sqrt(33.94 / 3), places=8)
        self.assertAlmostEqual(result["wape"], 10 / 55 * 100, places=8)

    def test_seed_has_three_products_and_documented_wma_results(self):
        expected = {
            "MTIE RPL Pump Cartridge": (18.80, 18.2, 6.0, 25.55),
            "MTIE RPL Filter Pack": (23.20, 12.1, 10.0, 27.61),
            "MTIE RPL Valve Kit": (12.40, 18.9, 4.0, 17.64),
        }
        products = seeded_products()
        self.assertEqual(len(products), 3)
        for name, _price, quantities, closing_stock in products:
            self.assertEqual(len(quantities), 6)
            forecast, wape, expected_stock, expected_replenishment = expected[name]
            self.assertAlmostEqual(forecasting.forecast_demand(list(quantities), "wma"), forecast)
            self.assertAlmostEqual(forecasting.backtest_demand(list(quantities), "wma")["wape"], wape, places=1)
            self.assertAlmostEqual(closing_stock, expected_stock)
            recommendation = forecasting.calculate_stock_recommendation(
                forecast, list(quantities), 15, 30, closing_stock
            )
            self.assertAlmostEqual(
                recommendation["suggested_qty"], expected_replenishment, places=2
            )

    def test_zero_demand_has_defined_zero_wape(self):
        result = forecasting.backtest_demand([0, 0, 0, 0, 0, 0], "wma")
        self.assertEqual(result, {"mae": 0.0, "rmse": 0.0, "wape": 0.0, "periods": 3})

    def test_pump_cartridge_stock_recommendation_matches_documented_example(self):
        result = forecasting.calculate_stock_recommendation(
            18.8, [12, 14, 13, 17, 18, 20], 15, 30, 6
        )
        self.assertAlmostEqual(result["safety_stock"], 3.35, places=2)
        self.assertAlmostEqual(result["target_stock"], 31.55, places=2)
        self.assertAlmostEqual(result["suggested_qty"], 25.55, places=2)

    def test_stock_above_target_does_not_create_negative_replenishment(self):
        result = forecasting.calculate_stock_recommendation(10, [10, 10, 10], 0, 30, 20)
        self.assertEqual(result["suggested_qty"], 0.0)

    def test_negative_planning_periods_are_rejected(self):
        with self.assertRaises(ValueError):
            forecasting.calculate_stock_recommendation(10, [10, 10, 10], -1, 30, 0)

    def test_unknown_method_is_rejected(self):
        with self.assertRaises(ValueError):
            forecasting.forecast_demand([1, 2, 3], "unknown")


class BpmnStructureTests(unittest.TestCase):
    def test_canonical_bpmn_has_connected_processes_and_resolved_references(self):
        result = validator.validate(ROOT / "bpmn" / "order_to_stock_replenishment.bpmn")
        self.assertEqual(result["processes"], 2)
        self.assertEqual(result["message_flows"], 3)


if __name__ == "__main__":
    unittest.main()

# -*- coding: utf-8 -*-
{
    "name": "MTIE Sales and Inventory Replenishment Planner",
    "version": "17.0.1.0.0",
    "summary": "Compare sales demand methods and plan stock replenishment",
    "category": "Sales/Inventory",
    "license": "LGPL-3",
    "depends": ["sale", "stock", "sale_stock"],
    "data": [
        "security/ir.model.access.csv",
        "views/replenishment_views.xml",
    ],
    "installable": True,
    "application": True,
}


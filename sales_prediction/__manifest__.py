# -*- coding: utf-8 -*-
{
    "name": "Sales Demand Forecast",
    "version": "17.0.1.0.0",
    "summary": "Forecast product demand from confirmed sales history",
    "category": "Sales/Reporting",
    "license": "LGPL-3",
    "depends": ["sale"],
    "data": [
        "security/ir.model.access.csv",
        "views/sale_dashboard.xml",
    ],
    "installable": True,
    "application": False,
}

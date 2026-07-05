"""Supported company-sector labels for financial risk scoring."""

from typing import TypedDict


class CompanySector(TypedDict):
    name: str
    description: str
    risk_category_weights: dict[str, float]


DEFAULT_COMPANY_SECTOR = "DEFAULT_UNKNOWN"


COMPANY_SECTORS: tuple[CompanySector, ...] = (
    {
        "name": DEFAULT_COMPANY_SECTOR,
        "description": (
            "Fallback profile used when the company's sector cannot be identified."
        ),
        "risk_category_weights": {
            "liquidity": 0.20,
            "solvency": 0.25,
            "capital_structure": 0.20,
            "cash_flow": 0.20,
            "profitability": 0.10,
            "efficiency": 0.05,
        },
    },
    {
        "name": "TECHNOLOGY_SOFTWARE",
        "description": (
            "Software, hardware, semiconductors, IT services, and technology platforms."
        ),
        "risk_category_weights": {
            "liquidity": 0.20,
            "solvency": 0.15,
            "capital_structure": 0.10,
            "cash_flow": 0.25,
            "profitability": 0.25,
            "efficiency": 0.05,
        },
    },
    {
        "name": "FINANCIAL_SERVICES",
        "description": (
            "Diversified financial institutions, asset managers, investment firms, "
            "and exchanges."
        ),
        "risk_category_weights": {
            "liquidity": 0.15,
            "solvency": 0.35,
            "capital_structure": 0.25,
            "cash_flow": 0.10,
            "profitability": 0.10,
            "efficiency": 0.05,
        },
    },
    {
        "name": "BANKS",
        "description": (
            "Commercial, retail, investment, and regional banking institutions."
        ),
        "risk_category_weights": {
            "liquidity": 0.10,
            "solvency": 0.35,
            "capital_structure": 0.35,
            "cash_flow": 0.05,
            "profitability": 0.10,
            "efficiency": 0.05,
        },
    },
    {
        "name": "INSURANCE",
        "description": (
            "Life, health, property & casualty insurers, and reinsurance companies."
        ),
        "risk_category_weights": {
            "liquidity": 0.15,
            "solvency": 0.35,
            "capital_structure": 0.25,
            "cash_flow": 0.10,
            "profitability": 0.10,
            "efficiency": 0.05,
        },
    },
    {
        "name": "CONSUMER_DISCRETIONARY",
        "description": (
            "Non-essential consumer goods and services such as retail, automotive, "
            "and leisure."
        ),
        "risk_category_weights": {
            "liquidity": 0.20,
            "solvency": 0.20,
            "capital_structure": 0.20,
            "cash_flow": 0.20,
            "profitability": 0.15,
            "efficiency": 0.05,
        },
    },
    {
        "name": "CONSUMER_STAPLES",
        "description": (
            "Essential consumer goods including food, beverages, household, and "
            "personal care products."
        ),
        "risk_category_weights": {
            "liquidity": 0.15,
            "solvency": 0.20,
            "capital_structure": 0.20,
            "cash_flow": 0.25,
            "profitability": 0.15,
            "efficiency": 0.05,
        },
    },
    {
        "name": "HEALTHCARE",
        "description": (
            "Pharmaceuticals, biotechnology, medical devices, healthcare providers, "
            "and life sciences."
        ),
        "risk_category_weights": {
            "liquidity": 0.20,
            "solvency": 0.20,
            "capital_structure": 0.15,
            "cash_flow": 0.20,
            "profitability": 0.20,
            "efficiency": 0.05,
        },
    },
    {
        "name": "INDUSTRIALS",
        "description": (
            "Manufacturing, aerospace, defense, engineering, construction, and "
            "industrial services."
        ),
        "risk_category_weights": {
            "liquidity": 0.15,
            "solvency": 0.25,
            "capital_structure": 0.25,
            "cash_flow": 0.20,
            "profitability": 0.10,
            "efficiency": 0.05,
        },
    },
    {
        "name": "ENERGY",
        "description": (
            "Oil & gas exploration, production, refining, pipelines, and renewable "
            "energy companies."
        ),
        "risk_category_weights": {
            "liquidity": 0.15,
            "solvency": 0.25,
            "capital_structure": 0.25,
            "cash_flow": 0.25,
            "profitability": 0.05,
            "efficiency": 0.05,
        },
    },
    {
        "name": "UTILITIES",
        "description": (
            "Electricity, natural gas, water, and other regulated utility providers."
        ),
        "risk_category_weights": {
            "liquidity": 0.10,
            "solvency": 0.30,
            "capital_structure": 0.30,
            "cash_flow": 0.20,
            "profitability": 0.05,
            "efficiency": 0.05,
        },
    },
    {
        "name": "REAL_ESTATE_REITS",
        "description": (
            "Real estate developers, property managers, and real estate investment "
            "trusts (REITs)."
        ),
        "risk_category_weights": {
            "liquidity": 0.10,
            "solvency": 0.30,
            "capital_structure": 0.30,
            "cash_flow": 0.20,
            "profitability": 0.05,
            "efficiency": 0.05,
        },
    },
    {
        "name": "MATERIALS",
        "description": (
            "Mining, chemicals, forestry, construction materials, metals, and "
            "packaging companies."
        ),
        "risk_category_weights": {
            "liquidity": 0.15,
            "solvency": 0.25,
            "capital_structure": 0.25,
            "cash_flow": 0.20,
            "profitability": 0.10,
            "efficiency": 0.05,
        },
    },
    {
        "name": "COMMUNICATION_SERVICES",
        "description": (
            "Telecommunications, media, entertainment, advertising, and digital "
            "communication platforms."
        ),
        "risk_category_weights": {
            "liquidity": 0.15,
            "solvency": 0.20,
            "capital_structure": 0.20,
            "cash_flow": 0.25,
            "profitability": 0.15,
            "efficiency": 0.05,
        },
    },
    {
        "name": "TRANSPORTATION_LOGISTICS",
        "description": (
            "Airlines, shipping, railroads, trucking, logistics, and freight "
            "transportation companies."
        ),
        "risk_category_weights": {
            "liquidity": 0.15,
            "solvency": 0.25,
            "capital_structure": 0.25,
            "cash_flow": 0.20,
            "profitability": 0.10,
            "efficiency": 0.05,
        },
    },
)


COMPANY_SECTOR_NAMES = tuple(sector["name"] for sector in COMPANY_SECTORS)
COMPANY_SECTORS_BY_NAME = {
    sector["name"]: sector
    for sector in COMPANY_SECTORS
}

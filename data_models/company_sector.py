"""Supported company-sector labels for financial risk scoring."""

from typing import TypedDict


class CompanySector(TypedDict):
    name: str
    description: str
    risk_category_weights: dict[str, float]
    tickers: tuple[str, ...]

DEFAULT_COMPANY_SECTOR = "DEFAULT_UNKNOWN"

COMPANY_SECTORS: tuple[CompanySector, ...] = (
    {
        "name": DEFAULT_COMPANY_SECTOR,
        "description": (
            "Fallback profile used when the company's sector cannot be identified."
        ),
		# Unknown sectors use a balanced profile, with slightly higher emphasis on
		# solvency and capital structure because debt risk is broadly relevant when
		# no industry-specific assumptions are available.
        "risk_category_weights": {
            "liquidity": 0.20,
            "solvency": 0.25,
            "capital_structure": 0.20,
            "cash_flow": 0.20,
            "profitability": 0.10,
            "efficiency": 0.05,
        },
        "tickers": (
            "AAPL", "MSFT", "NVDA", "JPM", "BAC", "UNH", "JNJ", "LLY",
            "PG", "KO", "WMT", "COST", "XOM", "CVX", "CAT", "GE",
            "NEE", "DUK", "PLD", "AMT", "LIN", "SHW", "UPS", "UNP",
        ),
    },
    {
        "name": "TECHNOLOGY_SOFTWARE",
        "description": (
            "Software, hardware, semiconductors, IT services, and technology platforms."
        ),
		# Technology companies are often asset-light and growth-oriented, so cash flow
		# and profitability receive higher weights, while capital structure is less
		# important than in debt-heavy sectors.
        "risk_category_weights": {
            "liquidity": 0.20,
            "solvency": 0.15,
            "capital_structure": 0.10,
            "cash_flow": 0.25,
            "profitability": 0.25,
            "efficiency": 0.05,
        },
        "tickers": (
            "AAPL", "MSFT", "NVDA", "AVGO", "ORCL", "CRM", "ADBE", "AMD",
            "INTC", "QCOM", "TXN", "AMAT", "LRCX", "MU", "KLAC", "ADI",
            "PANW", "CRWD", "FTNT", "SNPS", "CDNS", "ANSS", "INTU", "ADSK",
            "NOW", "WDAY", "TEAM", "DDOG", "SNOW", "NET", "MDB", "ZS",
            "OKTA", "HUBS", "DOCU", "ESTC", "PATH", "GTLB", "PLTR", "IBM",
        ),
    },
    {
        "name": "FINANCIAL_SERVICES",
        "description": (
            "Diversified financial institutions, asset managers, investment firms, "
            "and exchanges."
        ),
		# Diversified financial firms rely heavily on balance-sheet strength, leverage
		# control, and solvency, so solvency and capital structure dominate the score.	
        "risk_category_weights": {
            "liquidity": 0.15,
            "solvency": 0.35,
            "capital_structure": 0.25,
            "cash_flow": 0.10,
            "profitability": 0.10,
            "efficiency": 0.05,
        },
        "tickers": (
            "GS", "MS", "BLK", "BX", "KKR", "APO", "ARES", "TROW",
            "BEN", "AMP", "SCHW", "RJF", "LPLA", "EVR", "LAZ", "PJT",
            "CME", "ICE", "NDAQ", "CBOE", "SPGI", "MCO", "FDS", "MKTX",
            "AXP", "COF", "DFS", "SYF", "PYPL", "V", "MA", "FI",
            "FIS", "GPN", "JKHY", "BR",
        ),
    },
    {
        "name": "BANKS",
        "description": (
            "Commercial, retail, investment, and regional banking institutions."
        ),
		# Banks are structurally leveraged businesses, so solvency and capital
		# structure are the key risk drivers, while cash-flow metrics are less useful.
        "risk_category_weights": {
            "liquidity": 0.10,
            "solvency": 0.35,
            "capital_structure": 0.35,
            "cash_flow": 0.05,
            "profitability": 0.10,
            "efficiency": 0.05,
        },
        "tickers": (
            "JPM", "BAC", "WFC", "C", "USB", "PNC", "TFC", "COF",
            "FITB", "HBAN", "KEY", "CFG", "RF", "MTB", "ZION", "CMA",
            "ALLY", "FHN", "WAL", "EWBC", "BPOP", "SIVB", "NYCB", "OZK",
            "SNV", "CADE", "FNB", "CBSH", "WTFC", "BOKF", "PB", "ONB",
        ),
    },
    {
        "name": "INSURANCE",
        "description": (
            "Life, health, property & casualty insurers, and reinsurance companies."
        ),
		# Insurance companies depend on capital adequacy, reserves, and long-term
		# claim-paying capacity, so solvency and capital structure receive high weights.
        "risk_category_weights": {
            "liquidity": 0.15,
            "solvency": 0.35,
            "capital_structure": 0.25,
            "cash_flow": 0.10,
            "profitability": 0.10,
            "efficiency": 0.05,
        },
        "tickers": (
            "BRK-B", "AIG", "MET", "PRU", "ALL", "TRV", "PGR", "CB",
            "AFL", "HIG", "CINF", "WRB", "RNR", "RE", "EG", "ACGL",
            "CNA", "LNC", "GL", "VOYA", "UNM", "PRI", "ORI", "THG",
            "RLI", "SIGI", "MCY", "KMPR", "AFG", "AIZ",
        ),
    },
    {
        "name": "CONSUMER_DISCRETIONARY",
        "description": (
            "Non-essential consumer goods and services such as retail, automotive, "
            "and leisure."
        ),
		# Consumer discretionary companies are cyclical and demand-sensitive, so the
		# model keeps liquidity, solvency, capital structure, and cash flow balanced.
        "risk_category_weights": {
            "liquidity": 0.20,
            "solvency": 0.20,
            "capital_structure": 0.20,
            "cash_flow": 0.20,
            "profitability": 0.15,
            "efficiency": 0.05,
        },
        "tickers": (
            "AMZN", "TSLA", "HD", "LOW", "NKE", "SBUX", "MCD", "BKNG",
            "MAR", "HLT", "RCL", "CCL", "YUM", "CMG", "DRI", "DPZ",
            "TJX", "ROST", "BBY", "AZO", "ORLY", "AAP", "F", "GM",
            "LEN", "DHI", "PHM", "TOL", "WHR", "HAS", "MAT", "TPR",
            "RL", "LULU", "ULTA", "ETSY",
        ),
    },
    {
        "name": "CONSUMER_STAPLES",
        "description": (
            "Essential consumer goods including food, beverages, household, and "
            "personal care products."
        ),
		# Consumer staples companies usually have stable demand, so cash flow receives
		# the highest weight, with moderate emphasis on solvency and capital structure.
        "risk_category_weights": {
            "liquidity": 0.15,
            "solvency": 0.20,
            "capital_structure": 0.20,
            "cash_flow": 0.25,
            "profitability": 0.15,
            "efficiency": 0.05,
        },
        "tickers": (
            "WMT", "COST", "TGT", "PG", "KO", "PEP", "MDLZ", "CL",
            "KMB", "GIS", "KHC", "HSY", "K", "CPB", "CAG", "SJM",
            "HRL", "TSN", "MKC", "LW", "CHD", "CLX", "EL", "KDP",
            "MNST", "STZ", "BF-B", "KR", "SYY", "USFD", "CASY", "ACI",
        ),
    },
    {
        "name": "HEALTHCARE",
        "description": (
            "Pharmaceuticals, biotechnology, medical devices, healthcare providers, "
            "and life sciences."
        ),
		# Healthcare companies vary between stable providers and R&D-heavy firms, so
		# liquidity, solvency, cash flow, and profitability are kept relatively balanced.
        "risk_category_weights": {
            "liquidity": 0.20,
            "solvency": 0.20,
            "capital_structure": 0.15,
            "cash_flow": 0.20,
            "profitability": 0.20,
            "efficiency": 0.05,
        },
        "tickers": (
            "UNH", "ELV", "HUM", "CI", "CNC", "JNJ", "LLY", "MRK",
            "ABBV", "PFE", "BMY", "AMGN", "GILD", "VRTX", "REGN", "BIIB",
            "TMO", "DHR", "ABT", "ISRG", "SYK", "BSX", "MDT", "EW",
            "ZBH", "BAX", "BDX", "IDXX", "IQV", "HCA", "UHS", "DGX",
            "LH", "WAT", "A", "TECH",
        ),
    },
    {
        "name": "INDUSTRIALS",
        "description": (
            "Manufacturing, aerospace, defense, engineering, construction, and "
            "industrial services."
        ),
		# Industrials are often capital-intensive and cyclical, so solvency, capital
		# structure, and cash flow receive more emphasis than profitability.
        "risk_category_weights": {
            "liquidity": 0.15,
            "solvency": 0.25,
            "capital_structure": 0.25,
            "cash_flow": 0.20,
            "profitability": 0.10,
            "efficiency": 0.05,
        },
        "tickers": (
            "GE", "CAT", "DE", "HON", "RTX", "LMT", "NOC", "GD",
            "BA", "TXT", "TDG", "LHX", "EMR", "ETN", "ROK", "PH",
            "ITW", "DOV", "AME", "XYL", "IEX", "IR", "OTIS", "CARR",
            "JCI", "PCAR", "CMI", "FAST", "GWW", "URI", "MAS", "SWK",
            "PNR", "AOS", "ALLE", "HUBB",
        ),
    },
    {
        "name": "ENERGY",
        "description": (
            "Oil & gas exploration, production, refining, pipelines, and renewable "
            "energy companies."
        ),
		# Energy companies are capital-intensive and commodity-sensitive, so cash flow,
		# solvency, and capital structure are the main risk drivers.
        "risk_category_weights": {
            "liquidity": 0.15,
            "solvency": 0.25,
            "capital_structure": 0.25,
            "cash_flow": 0.25,
            "profitability": 0.05,
            "efficiency": 0.05,
        },
        "tickers": (
            "XOM", "CVX", "COP", "EOG", "OXY", "DVN", "FANG", "APA",
            "MRO", "HES", "CTRA", "MTDR", "PR", "SM", "MPC", "VLO",
            "PSX", "PBF", "DK", "SUN", "SLB", "HAL", "BKR", "NOV",
            "FTI", "WFRD", "KMI", "WMB", "OKE", "TRGP", "LNG", "ET",
            "EPD", "MPLX",
        ),
    },
    {
        "name": "UTILITIES",
        "description": (
            "Electricity, natural gas, water, and other regulated utility providers."
        ),
		# Utilities typically operate with high leverage and regulated cash flows, so
		# solvency and capital structure receive the highest weights.
        "risk_category_weights": {
            "liquidity": 0.10,
            "solvency": 0.30,
            "capital_structure": 0.30,
            "cash_flow": 0.20,
            "profitability": 0.05,
            "efficiency": 0.05,
        },
        "tickers": (
            "NEE", "DUK", "SO", "D", "AEP", "EXC", "SRE", "XEL",
            "PEG", "ED", "EIX", "WEC", "DTE", "ES", "FE", "PPL",
            "CMS", "CNP", "NI", "LNT", "ATO", "AEE", "EVRG", "PNW",
            "OGE", "IDA", "POR", "AVA", "MGEE", "ALE", "NWE", "BKH",
        ),
    },
    {
        "name": "REAL_ESTATE_REITS",
        "description": (
            "Real estate developers, property managers, and real estate investment "
            "trusts (REITs)."
        ),
		# Real estate and REITs are asset-heavy and leverage-dependent, so solvency,
		# capital structure, and cash flow drive most of the risk score.
        "risk_category_weights": {
            "liquidity": 0.10,
            "solvency": 0.30,
            "capital_structure": 0.30,
            "cash_flow": 0.20,
            "profitability": 0.05,
            "efficiency": 0.05,
        },
        "tickers": (
            "PLD", "AMT", "EQIX", "WELL", "SPG", "PSA", "O", "DLR",
            "VICI", "AVB", "EQR", "EXR", "IRM", "CBRE", "WY", "ARE",
            "INVH", "MAA", "ESS", "UDR", "CPT", "KIM", "REG", "FRT",
            "BXP", "VTR", "PEAK", "DOC", "NNN", "STAG", "REXR", "CUBE",
        ),
    },
    {
        "name": "MATERIALS",
        "description": (
            "Mining, chemicals, forestry, construction materials, metals, and "
            "packaging companies."
        ),
		# Materials companies are cyclical and capital-intensive, so solvency, capital
		# structure, and cash flow receive the most weight.
        "risk_category_weights": {
            "liquidity": 0.15,
            "solvency": 0.25,
            "capital_structure": 0.25,
            "cash_flow": 0.20,
            "profitability": 0.10,
            "efficiency": 0.05,
        },
        "tickers": (
            "LIN", "SHW", "APD", "ECL", "FCX", "NEM", "DD", "DOW",
            "NUE", "STLD", "X", "AA", "CE", "EMN", "ALB", "CF",
            "MOS", "FMC", "IFF", "AVNT", "HUN", "OLN", "ASH", "CC",
            "MLM", "VMC", "SUM", "EXP", "BCC", "PKG", "IP", "SEE",
            "BALL", "AMCR",
        ),
    },
    {
        "name": "COMMUNICATION_SERVICES",
        "description": (
            "Telecommunications, media, entertainment, advertising, and digital "
            "communication platforms."
        ),
        # Communication services companies combine stable telecom/media assets with
		# platform businesses, so cash flow is emphasized while leverage remains relevant.
		"risk_category_weights": {
            "liquidity": 0.15,
            "solvency": 0.20,
            "capital_structure": 0.20,
            "cash_flow": 0.25,
            "profitability": 0.15,
            "efficiency": 0.05,
        },
        "tickers": (
            "GOOGL", "GOOG", "META", "NFLX", "DIS", "CMCSA", "T", "VZ",
            "TMUS", "CHTR", "WBD", "PARA", "FOX", "FOXA", "LYV", "TTWO",
            "EA", "RBLX", "SPOT", "SNAP", "PINS", "MTCH", "IAC", "ROKU",
            "OMC", "IPG", "WPP", "ZD", "NYT", "GCI", "NWS", "NWSA",
        ),
    },
    {
        "name": "TRANSPORTATION_LOGISTICS",
        "description": (
            "Airlines, shipping, railroads, trucking, logistics, and freight "
            "transportation companies."
        ),
        # Transportation and logistics companies are asset-heavy and economically
	# sensitive, so solvency, capital structure, and cash flow carry higher weights.
		"risk_category_weights": {
            "liquidity": 0.15,
            "solvency": 0.25,
            "capital_structure": 0.25,
            "cash_flow": 0.20,
            "profitability": 0.10,
            "efficiency": 0.05,
        },
        "tickers": (
            "UPS", "FDX", "UNP", "CSX", "NSC", "DAL", "UAL", "AAL",
            "LUV", "ALK", "JBLU", "SKYW", "JBHT", "CHRW", "ODFL", "SAIA",
            "XPO", "ARCB", "KNX", "WERN", "SNDR", "MRTN", "HTLD", "HUBG",
            "EXPD", "LSTR", "MATX", "KEX", "GNK", "ZIM", "SBLK", "FRO",
        ),
    },
)

COMPANY_SECTOR_NAMES = tuple(sector["name"] for sector in COMPANY_SECTORS)
COMPANY_SECTORS_BY_NAME = {
    sector["name"]: sector
    for sector in COMPANY_SECTORS
}

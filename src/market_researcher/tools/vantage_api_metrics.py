import requests
import json
from dotenv import load_dotenv
import os

load_dotenv(override=True)

API_KEY = os.getenv("ALPHAVANTAGE_API_KEY")
SYMBOL = "MSFT"

def fetch_data(function, symbol):
    url = f"https://www.alphavantage.co/query?function={function}&symbol={symbol}&apikey={API_KEY}"
    response = requests.get(url)
    return response.json()

def get_financial_json(symbol):
    overview = fetch_data("OVERVIEW", symbol)
    income = fetch_data("INCOME_STATEMENT", symbol)
    balance = fetch_data("BALANCE_SHEET", symbol)
    cashflow = fetch_data("CASH_FLOW", symbol)

    # Safely handle missing data
    income_data = income.get("annualReports", [{}])[0]
    balance_data = balance.get("annualReports", [{}])[0]
    cashflow_data = cashflow.get("annualReports", [{}])[0]

    financials = {
        "symbol": symbol,
        "valuation": {
            "market_cap": overview.get("MarketCapitalization"),
            "pe_ratio": overview.get("PERatio"),
            "peg_ratio": overview.get("PEGRatio"),
            "eps": overview.get("EPS"),
            "price_to_book": overview.get("PriceToBookRatio"),
            "ev_to_revenue": overview.get("EVToRevenue"),
            "ev_to_ebitda": overview.get("EVToEBITDA"),
        },
        "performance": {
            "return_on_equity": overview.get("ReturnOnEquityTTM"),
            "return_on_assets": overview.get("ReturnOnAssetsTTM"),
            "profit_margin": overview.get("ProfitMargin"),
            "operating_margin": overview.get("OperatingMarginTTM"),
            "ebitda": income_data.get("ebitda"),
        },
        "financials": {
            "revenue": income_data.get("totalRevenue"),
            "net_income": income_data.get("netIncome"),
            "gross_profit": income_data.get("grossProfit"),
            "total_assets": balance_data.get("totalAssets"),
            "total_liabilities": balance_data.get("totalLiabilities"),
            "equity": balance_data.get("totalShareholderEquity"),
            "operating_cash_flow": cashflow_data.get("operatingCashflow"),
            "free_cash_flow": cashflow_data.get("freeCashFlow"),
            "capex": cashflow_data.get("capitalExpenditures"),
        },
        "liquidity": {
            "current_ratio": overview.get("CurrentRatio"),
            "quick_ratio": overview.get("QuickRatio"),
            "debt_to_equity": overview.get("DebtEquityRatio"),
            "book_value_per_share": overview.get("BookValue"),
        },
        "stock": {
            "dividend_yield": overview.get("DividendYield"),
            "dividend_per_share": overview.get("DividendPerShare"),
            "shares_outstanding": overview.get("SharesOutstanding"),
            "beta": overview.get("Beta"),
            "52_week_high": overview.get("52WeekHigh"),
            "52_week_low": overview.get("52WeekLow"),
        }
    }

    return financials

from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field

class VantageAPIMetricsToolInput(BaseModel):
    """Input schema for VantageAPIMetricsTool."""
    symbol: str = Field(..., description="Ticker symbol of the company (e.g., MSFT, AAPL)")

class VantageAPIMetricsTool(BaseTool):
    name: str = "Vantage API Metrics Tool"
    description: str = "Fetches company financial metrics from Alpha Vantage using a ticker symbol."
    args_schema: Type[BaseModel] = VantageAPIMetricsToolInput

    def _run(self, symbol: str):
        """Fetch metrics for the given ticker symbol using Alpha Vantage API."""
        return get_financial_json(symbol)

# Get data and print as JSON
if __name__ == "__main__":
    msft_data = get_financial_json(SYMBOL)
    # Pretty print
    print(json.dumps(msft_data, indent=4))
    # Optional: save to file
    with open(f"{SYMBOL}_financials.json", "w") as f:
        json.dump(msft_data, f, indent=4)

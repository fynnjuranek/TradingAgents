from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

from dotenv import load_dotenv

# Load environment variables from .env file (e.g., for GOOGLE_API_KEY)
load_dotenv()

# The default_config is now set to use Google and Spark.
# We will create a custom config to override parts of it for this test run.
config = DEFAULT_CONFIG.copy()

# --- GABI Project Integration & Hybrid Test Setup ---

# 1. Configure the path to your Delta Lake.
# This relative path works if you run from the 'dadp' project root.
config["data_lake_path"] = "gabi_data_lake" 

# 2. Configure data vendors for a hybrid run.
# We want to test the news pipeline, but use online APIs for everything else.
print("--- Running in HYBRID mode ---")
print("News will be read from Delta Lake (spark).")
print("Other data will be fetched from online APIs (yfinance, alpha_vantage).")

config["data_vendors"] = {
    # Use online API for now, as the market data pipeline is not yet built.
    "core_stock_apis": "yfinance",
    "technical_indicators": "yfinance",
    
    # Use our new pipeline for news data.
    "news_data": "spark",
    
    # Use online API for fundamentals.
    "fundamental_data": "alpha_vantage",
}

# The LLM provider is already set to 'google' in the default_config.
# No need to change it here unless you want to test something different.

# Initialize with our custom hybrid config
ta = TradingAgentsGraph(debug=True, config=config)

# Forward propagate for a specific stock and date
# This will now use the hybrid data source configuration.
# TODO: need to parametrize the company and trade date.
#  Need to get it out of the ingestion with kafka and result of spark
#  And propagate company name to broker API
_, decision = ta.propagate("NVDA", "2025-06-12")
print("--- Final Decision ---")
print(decision)

# Memorize mistakes and reflect
# ta.reflect_and_remember(1000) # parameter is the position returns

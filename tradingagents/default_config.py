import os

DEFAULT_CONFIG = {
    "project_dir": os.path.abspath(os.path.join(os.path.dirname(__file__), ".")),
    "results_dir": os.getenv("TRADINGAGENTS_RESULTS_DIR", "./results"),
    "data_dir": "/Users/yluo/Documents/Code/ScAI/FR1-data",
    "data_cache_dir": os.path.join(
        os.path.abspath(os.path.join(os.path.dirname(__file__), ".")),
        "dataflows/data_cache",
    ),
    # --- GABI Project Configuration ---
    # LLM settings updated to use Google Gemini
    "llm_provider": "google",
    "deep_think_llm": "gemini-2.5-flash",
    "quick_think_llm": "gemini-2.5-flash",
    "GOOGLE_API_KEY": "",
    # The backend_url is not needed for Google, the library uses the API key from the .env file
    "backend_url": None,
    # Data vendor configuration updated to use the Delta Lake exclusively
    "data_vendors": {
        "core_stock_apis": "spark",       # Use Delta Lake via spark_lake_reader
        "technical_indicators": "spark",  # Use Delta Lake via spark_lake_reader
        "fundamental_data": "spark",      # Use Delta Lake via spark_lake_reader
        "news_data": "spark",             # Use Delta Lake via spark_lake_reader
    },
    # --- Original Settings ---
    # Debate and discussion settings
    "max_debate_rounds": 1,
    "max_risk_discuss_rounds": 1,
    "max_recur_limit": 100,
    
    # Tool-level configuration (can be used to override category settings if needed)
    "tool_vendors": {
        # Example: "get_stock_data": "yfinance", # Would override the "spark" default
    },
}

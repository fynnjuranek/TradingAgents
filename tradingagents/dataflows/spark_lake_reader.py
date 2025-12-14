"""
This module provides functions to read curated data from a Delta Lake,
which is populated by the Spark pipeline (GABI project).

It uses the 'deltalake' library to efficiently query the Delta tables
without needing a running Spark session. This is ideal for the TradingAgents
who need specific data points on demand.
"""

from deltalake import DeltaTable
import pandas as pd
from typing import Dict, Any

# --- Configuration ---
# Set the root path to your data lake.
# This relative path assumes you run the main script from the project root 'dadp'.
DATA_LAKE_PATH = "gabi_data_lake" 

def _get_delta_table(table_name: str) -> DeltaTable:
    """Helper function to get a DeltaTable instance."""
    table_path = f"{DATA_LAKE_PATH}/{table_name}"
    try:
        # allow_interactive_credentials=True might be needed for cloud access
        return DeltaTable(table_path)
    except Exception as e:
        print(f"Could not load Delta Table '{table_name}' from path '{table_path}': {e}")
        raise

# --- Reader Functions ---

def read_stock_data_from_lake(ticker: str, start_date: str, end_date: str) -> pd.DataFrame:
    """
    Reads historical stock data (OHLCV) for a given ticker and date range
    from the 'curated_market_data' Delta table.
    
    NOTE: This function is a placeholder until the market data pipeline is built.
    """
    try:
        dt = _get_delta_table("curated_market_data")
        df = dt.to_pandas(
            filters=[
                ('ticker', '=', ticker),
                ('date', '>=', start_date),
                ('date', '<=', end_date)
            ]
        )
        if df.empty:
            print(f"No stock data found for '{ticker}' in Delta Lake.")
            return pd.DataFrame()
        
        # TODO: Ensure column names match what the rest of the system expects.
        return df
    except Exception as e:
        print(f"Error reading stock data for '{ticker}' from Delta Lake: {e}")
        # Returning an empty DataFrame ensures the agent doesn't crash.
        return pd.DataFrame()

def read_news_from_lake(ticker: str, trade_date: str, limit: int = 20) -> Dict[str, Any]:
    """
    Reads the latest news articles from the 'curated_news' Delta table.

    NOTE: The current implementation reads general news as the RSS pipeline does not
    associate news with specific tickers. The 'ticker' argument is ignored.

    Args:
        ticker: The stock ticker symbol (currently ignored).
        trade_date: The date of interest. Fetches news up to this date.
        limit: The maximum number of news articles to return.

    Returns:
        A dictionary formatted for the news analyst agent.
    """
    try:
        dt = _get_delta_table("curated_news")
        
        # Read the latest news up to the trade_date, without a ticker filter.
        # This assumes the 'published' column can be parsed to a date.
        # For efficiency, you might want to partition your Delta table by date.
        df = dt.to_pandas(filters=[('published', '<=', trade_date)])
        
        if df.empty:
            print("No news found in Delta Lake for the given date range.")
            return {"feed": []}
        
        # Convert 'published' to datetime objects for sorting
        # The format might need adjustment based on what's in your data
        df['published_dt'] = pd.to_datetime(df['published'], errors='coerce')
        
        # Sort by date and take the most recent articles
        df_sorted = df.sort_values(by='published_dt', ascending=False).head(limit)

        # Format the output to match what the news analyst agent expects.
        news_feed = [
            {
                "title": row.title,
                "url": row.link,
                "time_published": row.published, # Keep original string format
                "summary": row.summary,
                "source": row.source,
            }
            for index, row in df_sorted.iterrows()
        ]
        return {"feed": news_feed}

    except Exception as e:
        print(f"Error reading news data for '{ticker}' from Delta Lake: {e}")
        return {"feed": []}

# TODO: Implement the market data pipeline (Producer & Spark Consumer)
# and then test 'read_stock_data_from_lake' again.

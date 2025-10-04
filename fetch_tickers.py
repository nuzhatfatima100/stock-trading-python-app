"""
Fetch all active stock tickers from Polygon.io API and save to CSV.
"""

import requests
import os
import csv
import time
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configuration
POLYGON_API_KEY = os.getenv("POLYGON_API_KEY")
BASE_URL = "https://api.polygon.io/v3/reference/tickers"
LIMIT = 1000
OUT_CSV = "tickers.csv"

# Expected schema for CSV output
EXAMPLE_SCHEMA = {
    'ticker': 'HUM', 
    'name': 'Humana Inc.',
    'market': 'stocks',
    'locale': 'us',
    'primary_exchange': 'XNYS', 
    'type': 'CS', 
    'active': True,
    'currency_name': 'usd',
    'cik': '0000049071', 
    'composite_figi': 'BBG000BLKK03', 
    'share_class_figi': 'BBG001S5S1X6',
    'last_updated_utc': '2025-09-15T06:04:58.615266043Z'
}

FIELDNAMES = list(EXAMPLE_SCHEMA.keys())


def get_json(url: str, params: dict | None = None, retries: int = 10, timeout: int = 30) -> dict:
    """
    GET JSON with basic handling for rate limits (429) and transient errors.
    
    Args:
        url: The URL to fetch
        params: Query parameters
        retries: Number of retry attempts
        timeout: Request timeout in seconds
        
    Returns:
        JSON response as dictionary
        
    Raises:
        RuntimeError: If request fails after retries or API returns error
    """
    backoff = 15  # Start with 15 seconds for rate limit retries
    for attempt in range(retries):
        try:
            resp = requests.get(url, params=params, timeout=timeout)
            
            # Handle rate limiting
            if resp.status_code == 429:
                print(f"Rate limited. Waiting {backoff}s before retry...")
                time.sleep(backoff)
                backoff *= 1.5  # Increase by 50% each time
                continue
            
            # Check for HTTP errors
            if not resp.ok:
                raise RuntimeError(f"HTTP {resp.status_code}: {resp.text}")
            
            data = resp.json()
            
            # Check for Polygon API errors
            if data.get("status") == "ERROR":
                raise RuntimeError(f"Polygon error: {data.get('error')}")
            
            return data
            
        except requests.exceptions.RequestException as e:
            print(f"Request failed (attempt {attempt + 1}/{retries}): {e}")
            if attempt < retries - 1:
                time.sleep(backoff)
                backoff *= 2
            else:
                raise
    
    raise RuntimeError("Too many retries fetching data (rate limited or transient error).")


def main():
    """Main function to fetch all tickers and save to CSV."""
    
    # Validate API key
    if not POLYGON_API_KEY:
        raise ValueError("POLYGON_API_KEY not found. Please set it in your .env file.")
    
    print(f"Using API Key: {POLYGON_API_KEY[:10]}...")
    print(f"Fetching stock tickers from Polygon.io...")
    
    # Initial request parameters
    params = {
        "market": "stocks",
        "active": "true",
        "order": "asc",
        "limit": LIMIT,
        "sort": "ticker",
        "apiKey": POLYGON_API_KEY,
    }

    url = BASE_URL
    total = 0
    page = 1

    # Write results to CSV
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES, extrasaction="ignore")
        writer.writeheader()

        while True:
            print(f"Fetching page {page}...")
            
            # First call uses full params; subsequent calls pass only apiKey with next_url
            data = get_json(url, params if url == BASE_URL else {"apiKey": POLYGON_API_KEY})

            results = data.get("results", [])
            
            # Write each ticker to CSV
            for item in results:
                # Ensure every row has exactly the schema keys; fill missing with ""
                row = {k: item.get(k, "") for k in FIELDNAMES}
                writer.writerow(row)
            
            total += len(results)
            print(f"Page {page}: wrote {len(results)} rows (total {total})")

            # Check for next page
            next_url = data.get("next_url")
            if not next_url:
                break

            url = next_url
            params = None
            page += 1
            
            # Longer delay to respect rate limits (especially for free tier)
            # Free tier: 5 requests/minute = 12 seconds between requests
            time.sleep(12.5)

    print(f"\n✓ Done! Saved {total} tickers to {OUT_CSV}")


if __name__ == "__main__":
    main()


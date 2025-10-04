# Stock Trading Python App

A Python application to fetch and manage stock ticker data from Polygon.io API.

## Features

- Fetches all active stock tickers from Polygon.io
- Handles pagination automatically
- Exports data to CSV format
- Includes retry logic and rate limit handling
- Uses environment variables for secure API key management

## Prerequisites

- Python 3.10 or higher
- Polygon.io API key (get one at [polygon.io](https://polygon.io/))

## Installation

1. Clone this repository:
```bash
cd stock-trading-python-app
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up your environment variables:
   - Copy `.env.example` to `.env`:
     ```bash
     cp .env.example .env
     ```
   - Edit `.env` and add your Polygon.io API key:
     ```
     POLYGON_API_KEY=your_actual_api_key_here
     ```

## Usage

### Fetch Stock Tickers

Run the main script to fetch all active stock tickers:

```bash
python fetch_tickers.py
```

This will:
- Connect to Polygon.io API
- Fetch all active stock tickers (with pagination)
- Save the results to `tickers.csv`

### Output Format

The `tickers.csv` file contains the following columns:
- `ticker`: Stock ticker symbol
- `name`: Company name
- `market`: Market type (stocks)
- `locale`: Locale (us)
- `primary_exchange`: Primary exchange code
- `type`: Security type
- `active`: Active status
- `currency_name`: Currency
- `cik`: CIK number
- `composite_figi`: Composite FIGI
- `share_class_figi`: Share class FIGI
- `last_updated_utc`: Last update timestamp

## Project Structure

```
stock-trading-python-app/
├── fetch_tickers.py      # Main script to fetch tickers
├── requirements.txt      # Python dependencies
├── .env.example         # Environment variable template
├── .env                 # Your actual environment variables (not in git)
├── .gitignore          # Git ignore rules
├── README.md           # This file
└── tickers.csv         # Output file (generated)
```

## Error Handling

The application includes:
- **Rate limit handling**: Automatically retries with exponential backoff
- **Network error handling**: Retries transient network errors
- **API error checking**: Validates Polygon.io API responses

## API Rate Limits

Polygon.io has different rate limits depending on your subscription tier:
- Free tier: 5 requests per minute
- Basic tier: More requests allowed

The script includes gentle pacing (0.2s between requests) to avoid hitting rate limits.

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is open source and available under the MIT License.

## Resources

- [Polygon.io API Documentation](https://polygon.io/docs/stocks)
- [Python Requests Documentation](https://requests.readthedocs.io/)


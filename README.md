# Google Sheets Portfolio Tracker (MVP)

Automate investment portfolio tracking into Google Sheets. Reads transactions from a CSV, computes current positions and values using Yahoo Finance, and writes a clean table to a target spreadsheet.

## Features
- Read simple `transactions.csv` (BUY/SELL) and compute per-ticker positions
- Fetch latest prices via `yfinance`
- Update a Google Sheet worksheet named `Positions`
- Service-account based auth; easy to schedule locally or via CI

## Quickstart
1. Create a Google Cloud service account and download its JSON key.
2. Create a Google Sheet (e.g., "Portfolio Tracker"). Share it with the service account email.
3. Copy `.env.example` to `.env` and set paths/names:

```
GOOGLE_SERVICE_ACCOUNT_JSON=credentials/service_account.json
SPREADSHEET_NAME=Portfolio Tracker
TRANSACTIONS_CSV=data/transactions.csv
```

4. Install dependencies:

```
python -m pip install -r requirements.txt
```

5. Run the updater:

```
python update_sheet.py
```

If successful, you'll see a `Positions` tab with columns: Ticker, Quantity, Avg Cost, Price, Cost Basis, Market Value, Unrealized P&L.

## CSV Format
Example at `data/transactions.csv`:

```
date,ticker,side,quantity,price,fee
2024-01-02,AAPL,BUY,10,180,1
2024-02-03,AAPL,BUY,5,185,1
2024-03-10,MSFT,BUY,3,400,0
2024-06-15,AAPL,SELL,3,190,0
```

Columns required: `date,ticker,side,quantity,price` (optional `fee`). Sides are `BUY` or `SELL`.

## Scheduling (Windows Task Scheduler)
- Create a Basic Task -> Trigger daily -> Action: Start a program
- Program/script:
```
"%SystemRoot%\\System32\\WindowsPowerShell\\v1.0\\powershell.exe"
```
- Add arguments:
```
-ExecutionPolicy Bypass -NoProfile -Command "Push-Location 'c:\\Users\\YOURUSER\\Desktop\\dev-freelancing\\gs-port-tracker'; python -m pip install -r requirements.txt; python update_sheet.py; Pop-Location"
```

## Notes
- You may set `SPREADSHEET_ID` instead of name. If both set, ID wins.
- Errors about credentials typically mean the service account JSON path is wrong or the Sheet isn't shared to the service account email.
- Extend by adding a `Holdings` tab per account, or a `Transactions` mirror.

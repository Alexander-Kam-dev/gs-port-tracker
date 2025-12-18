import os
from dotenv import load_dotenv
from sheets_client import open_spreadsheet, write_dataframe
from portfolio import load_transactions, compute_positions, positions_dataframe
from prices import get_current_prices


def _clean(val: str | None) -> str | None:
    if val is None:
        return None
    s = str(val).strip().strip("'").strip('"')
    return s if s else None


def main():
    # Load environment variables from .env
    load_dotenv()

    tx_csv = os.getenv("TRANSACTIONS_CSV", "data/transactions.csv")
    if not os.path.exists(tx_csv):
        raise FileNotFoundError(f"Transactions CSV not found: {tx_csv}")

    txs = load_transactions(tx_csv)
    positions = compute_positions(txs)
    tickers = list(positions.keys())

    prices = get_current_prices(tickers)
    df = positions_dataframe(positions, prices)

    sheet_id = _clean(os.getenv("SPREADSHEET_ID"))
    sheet_name = _clean(os.getenv("SPREADSHEET_NAME"))
    # Prefer ID; if present ignore name to avoid name-based lookup errors
    ss = open_spreadsheet(spreadsheet_id=sheet_id, name=None if sheet_id else sheet_name)

    write_dataframe(ss, "Positions", df)
    print("✅ Updated Google Sheet tab 'Positions' with latest portfolio snapshot.")


if __name__ == "__main__":
    main()

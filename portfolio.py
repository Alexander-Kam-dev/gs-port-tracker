from __future__ import annotations

from dataclasses import dataclass
from typing import List, Dict, Tuple
import pandas as pd


@dataclass
class Transaction:
    date: str
    ticker: str
    side: str  # BUY or SELL
    quantity: float
    price: float
    fee: float = 0.0


def load_transactions(csv_path: str) -> List[Transaction]:
    df = pd.read_csv(csv_path)
    df.columns = [c.strip().lower() for c in df.columns]
    required = {"date", "ticker", "side", "quantity", "price"}
    if not required.issubset(set(df.columns)):
        missing = required - set(df.columns)
        raise ValueError(f"Missing columns in transactions CSV: {missing}")

    txs: List[Transaction] = []
    for _, row in df.iterrows():
        txs.append(
            Transaction(
                date=str(row["date"]),
                ticker=str(row["ticker"]).upper().strip(),
                side=str(row["side"]).upper().strip(),
                quantity=float(row["quantity"]),
                price=float(row["price"]),
                fee=float(row.get("fee", 0.0) or 0.0),
            )
        )
    return txs


def compute_positions(transactions: List[Transaction]) -> Dict[str, Dict[str, float]]:
    positions: Dict[str, Dict[str, float]] = {}

    for tx in transactions:
        if tx.ticker not in positions:
            positions[tx.ticker] = {"quantity": 0.0, "cost_basis": 0.0}

        pos = positions[tx.ticker]
        if tx.side == "BUY":
            total_cost = tx.quantity * tx.price + tx.fee
            pos["cost_basis"] += total_cost
            pos["quantity"] += tx.quantity
        elif tx.side == "SELL":
            # Realized P&L not tracked here; reduce quantity and proportional cost basis
            sell_qty = min(tx.quantity, pos["quantity"]) if pos["quantity"] > 0 else 0.0
            if sell_qty > 0:
                avg_cost = pos["cost_basis"] / pos["quantity"] if pos["quantity"] else 0.0
                pos["cost_basis"] -= avg_cost * sell_qty
                pos["quantity"] -= sell_qty
        else:
            # Ignore unknown sides
            continue

    # Compute average cost
    for t, pos in positions.items():
        qty = pos["quantity"]
        pos["avg_cost"] = (pos["cost_basis"] / qty) if qty else 0.0

    return positions


def positions_dataframe(positions: Dict[str, Dict[str, float]], prices: Dict[str, float]) -> pd.DataFrame:
    rows: List[Tuple] = []
    for ticker, pos in positions.items():
        qty = float(pos.get("quantity", 0.0))
        avg_cost = float(pos.get("avg_cost", 0.0))
        price = float(prices.get(ticker, 0.0))
        market_value = qty * price
        cost = qty * avg_cost
        unrealized_pl = market_value - cost
        rows.append((ticker, qty, avg_cost, price, cost, market_value, unrealized_pl))

    df = pd.DataFrame(
        rows,
        columns=[
            "Ticker",
            "Quantity",
            "Avg Cost",
            "Price",
            "Cost Basis",
            "Market Value",
            "Unrealized P&L",
        ],
    )
    df = df.sort_values("Market Value", ascending=False).reset_index(drop=True)
    return df

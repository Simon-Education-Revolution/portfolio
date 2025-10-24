"""
an app to track my stock portfolio performance

"""
import datetime as dt
import json
from pathlib import Path
from typing import TypedDict

from rich.pretty import pprint

POSITION_PATH = "positions.json"

class Transaction(TypedDict):
    date: str
    ticker: str
    price: float
    quantity: float
    buy: bool


def load_transactions() -> list[Transaction]:
    """
    load position data from .json file
    """
    return json.loads(Path(POSITION_PATH).read_text())




type Ticker = str
type Cost = float

class Position(TypedDict):
    quantity: float
    price: float

type Portfolio = dict[Ticker, Position]

def modify_portfolio(transaction: Transaction, portfolio: Portfolio) -> dict:
    ticker = transaction["ticker"]
    if transaction["ticker"] in portfolio: 
        current = portfolio[ticker]
        tx_qty, tx_price = transaction["quantity"], transaction["price"]
        qty, price = current["quantity"], current["price"]
        if transaction["buy"] == True:
            new_qty = qty + transaction["quantity"]
            # to find avg price per share:
            # (q1 * p1 + q2 * p2) / nq
            new_price = (qty * price + tx_qty * tx_price) / new_qty
            portfolio[ticker] = {"quantity": new_qty, "price": new_price}
        else: 
            new_qty = qty - transaction["quantity"]
            portfolio[ticker] = {"quantity": new_qty, "price": price}
    else:
        portfolio[ticker] = {"price": transaction["price"], "quantity": transaction["quantity"]}
    return portfolio


def calculate_portfolio_value(portfolio: Portfolio, date: dt.date) -> float:
    ...


def get_performance(transactions: list[Transaction]):
    """
    Calculate the performance of `transactions`.
    """
    performance_dict = {}
    portfolio: dict[Ticker, Position] = {}
    date = None
    for idx, transaction in enumerate(transactions):
        if date is None:
            date_str = transaction["date"]
            date = dt.date.fromisoformat(date_str)
        tx_date = dt.date.fromisoformat(transaction["date"])
        # TODO: the portfolio is successfully built up, 
        # but something is probably wrong with these conditionals,
        # as evidenced by the fact that the `else` is currently
        # never executed.
        if date < tx_date:
            print(f'transaction number {idx}, adding to portfolio')
            portfolio = modify_portfolio(transaction, portfolio)
        else:
            print(f"{date=} is not equal to {tx_date=}")
            while date != tx_date:
                portfolio_value = calculate_portfolio_value(portfolio, date)
                performance_dict[date] = portfolio_value            
                date += dt.timedelta(days=1)
    pprint(portfolio)


def main():
    """
    Calculate performance and print it to stdout
    """
    # 1: load transactions
    transactions = load_transactions()
    # 2: get performance of transactions
    performance = get_performance(transactions)
    # 3: print to stdout
    print_performance(performance)
main()

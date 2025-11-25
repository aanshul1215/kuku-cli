from typing import List

import db
from app.domain.models import Portfolio, Investment
from app.domain.errors import DomainError, NotFound


class PortfoliosService:
    """Operations for viewing and modifying user portfolios."""

    # -------- basic portfolio operations --------

    def list_for_user(self, username: str) -> List[Portfolio]:
        return db.get_user_portfolios(username)

    def create_portfolio(self, username: str, name: str, description: str) -> Portfolio:
        pid = db.get_next_portfolio_id()
        p = Portfolio(id=pid, name=name, description=description)
        db.add_portfolio(username, p)
        return p

    def delete_portfolio(self, username: str, portfolio_id: int) -> None:
        plist = db.get_user_portfolios(username)
        portfolio = next((p for p in plist if p.id == portfolio_id), None)
        if portfolio is None:
            raise NotFound("Invalid portfolio id.")

        if portfolio.holdings:
            raise DomainError(
                "Portfolio holdings must be fully liquidated before deletion."
            )

        db.delete_portfolio(username, portfolio_id)

    # -------- marketplace: buy --------

    def buy_security(
        self, username: str, portfolio_id: int, ticker: str, quantity: int
    ) -> None:
        if quantity <= 0:
            raise DomainError("Quantity must be positive.")

        # Validate user & portfolio
        user = db.get_user(username)
        plist = db.get_user_portfolios(username)
        portfolio = next((p for p in plist if p.id == portfolio_id), None)
        if portfolio is None:
            raise NotFound("Invalid portfolio id.")

        # Validate ticker
        if ticker not in db.securities:
            raise DomainError("Invalid ticker symbol.")

        sec = db.securities[ticker]
        order_amount = sec.price * quantity

        if order_amount > user.balance:
            raise DomainError("Buy order exceeds your current balance.")

        # Adjust user balance
        user.balance -= order_amount

        # Adjust portfolio holdings
        existing = next(
            (inv for inv in portfolio.holdings if inv.ticker == ticker), None
        )
        if existing:
            existing.quantity += quantity
        else:
            portfolio.holdings.append(
                Investment(ticker=ticker, quantity=quantity, purchase_price=sec.price)
            )

    # -------- harvest: sell --------

    def harvest_investment(
        self,
        username: str,
        portfolio_id: int,
        ticker: str,
        quantity: int,
        sale_price: float,
    ) -> None:
        if quantity <= 0:
            raise DomainError("Quantity must be positive.")
        if sale_price <= 0:
            raise DomainError("Sale price must be positive.")

        user = db.get_user(username)
        plist = db.get_user_portfolios(username)
        portfolio = next((p for p in plist if p.id == portfolio_id), None)
        if portfolio is None:
            raise NotFound("Invalid portfolio id.")

        inv = next((i for i in portfolio.holdings if i.ticker == ticker), None)
        if inv is None:
            raise NotFound("Investment does not exist in this portfolio.")

        if quantity > inv.quantity:
            raise DomainError("Quantity exceeds your current holdings.")

        proceeds = quantity * sale_price
        user.balance += proceeds

        if quantity == inv.quantity:
            portfolio.holdings.remove(inv)
        else:
            inv.quantity -= quantity

# app/services/market.py

from typing import List, Optional

from app.db.connections import SessionLocal
from app.domain.orm import (
    User,
    Portfolio,
    Security,
    Investment,
    Transaction,
)


class MarketService:
    """
    Handles viewing securities, buy orders and sell (harvest) orders.

    Everything is done with simple SQLAlchemy code on purpose.
    """

    # ---------- helpers ----------

    @staticmethod
    def _get_security_by_ticker(session, ticker: str) -> Optional[Security]:
        return session.query(Security).filter_by(ticker=ticker).first()

    @staticmethod
    def list_securities() -> List[Security]:
        """
        Return all available securities.
        """
        session = SessionLocal()
        try:
            return session.query(Security).order_by(Security.ticker).all()
        finally:
            session.close()

    # ---------- BUY ----------

    @staticmethod
    def buy_security(
        user_id: int,
        portfolio_id: int,
        ticker: str,
        quantity: int,
    ) -> Optional[Investment]:
        """
        Place a buy order:
        - check portfolio and user exist
        - check security by ticker
        - check user has enough balance
        - update / create Investment row
        - update user balance
        - create Transaction row of type BUY

        Returns Investment if success, None if any validation fails.
        """
        if quantity <= 0:
            return None

        session = SessionLocal()
        try:
            user = session.query(User).filter_by(id=user_id).first()
            portfolio = session.query(Portfolio).filter_by(id=portfolio_id).first()
            if user is None or portfolio is None or portfolio.user_id != user.id:
                return None

            security = MarketService._get_security_by_ticker(session, ticker)
            if security is None:
                return None

            cost = security.price * quantity
            if user.balance < cost:
                return None

            # find existing investment in this portfolio for this security
            investment = (
                session.query(Investment)
                .filter_by(portfolio_id=portfolio.id, security_id=security.id)
                .first()
            )

            if investment is None:
                # create new investment
                investment = Investment(
                    portfolio_id=portfolio.id,
                    security_id=security.id,
                    quantity=quantity,
                    purchase_price=security.price,
                )
                session.add(investment)
            else:
                # update quantity and average purchase price
                old_qty = investment.quantity
                old_price = investment.purchase_price
                new_qty = old_qty + quantity
                avg_price = (old_qty * old_price + quantity * security.price) / new_qty
                investment.quantity = new_qty
                investment.purchase_price = avg_price

            # update user balance
            user.balance = user.balance - cost

            # record transaction
            tx = Transaction(
                type="BUY",
                quantity=quantity,
                price=security.price,
                user_id=user.id,
                portfolio_id=portfolio.id,
                security_id=security.id,
            )
            session.add(tx)

            session.commit()
            session.refresh(investment)
            return investment

        finally:
            session.close()

    # ---------- SELL (HARVEST) ----------

    @staticmethod
    def sell_security(
        user_id: int,
        portfolio_id: int,
        ticker: str,
        quantity: int,
        sale_price: float,
    ) -> bool:
        """
        Sell (harvest) an investment:
        - validate portfolio, user, security
        - check investment exists
        - check quantity <= current holding
        - update / remove Investment row
        - update user balance (add proceeds)
        - create Transaction row of type SELL

        Returns True if successful, False otherwise.
        """
        if quantity <= 0 or sale_price <= 0:
            return False

        session = SessionLocal()
        try:
            user = session.query(User).filter_by(id=user_id).first()
            portfolio = session.query(Portfolio).filter_by(id=portfolio_id).first()
            if user is None or portfolio is None or portfolio.user_id != user.id:
                return False

            security = MarketService._get_security_by_ticker(session, ticker)
            if security is None:
                return False

            investment = (
                session.query(Investment)
                .filter_by(portfolio_id=portfolio.id, security_id=security.id)
                .first()
            )
            if investment is None:
                return False

            if quantity > investment.quantity:
                return False

            # update or remove investment
            if quantity == investment.quantity:
                session.delete(investment)
            else:
                investment.quantity = investment.quantity - quantity

            # update user balance (add sale proceeds)
            proceeds = sale_price * quantity
            user.balance = user.balance + proceeds

            # record transaction
            tx = Transaction(
                type="SELL",
                quantity=quantity,
                price=sale_price,
                user_id=user.id,
                portfolio_id=portfolio.id,
                security_id=security.id,
            )
            session.add(tx)

            session.commit()
            return True

        finally:
            session.close()

    # ---------- TRANSACTION QUERIES ----------

    @staticmethod
    def get_transactions_for_user(user_id: int) -> List[Transaction]:
        session = SessionLocal()
        try:
            return (
                session.query(Transaction)
                .filter_by(user_id=user_id)
                .order_by(Transaction.timestamp)
                .all()
            )
        finally:
            session.close()

    @staticmethod
    def get_transactions_for_portfolio(portfolio_id: int) -> List[Transaction]:
        session = SessionLocal()
        try:
            return (
                session.query(Transaction)
                .filter_by(portfolio_id=portfolio_id)
                .order_by(Transaction.timestamp)
                .all()
            )
        finally:
            session.close()

    @staticmethod
    def get_transactions_for_security(security_id: int) -> List[Transaction]:
        session = SessionLocal()
        try:
            return (
                session.query(Transaction)
                .filter_by(security_id=security_id)
                .order_by(Transaction.timestamp)
                .all()
            )
        finally:
            session.close()
from app.services.users import UsersService
from app.services.portfolios import PortfolioService
from app.services.market import MarketService


def test_buy_security():
    user = UsersService.get_user_by_username("admin")
    p = PortfolioService.create_portfolio(user.id, "TestP")
    inv = MarketService.buy_security(user.id, p.id, "AAPL", 3)
    assert inv.quantity == 3
    assert inv.purchase_price == 150.0


def test_sell_security():
    user = UsersService.get_user_by_username("admin")
    p = PortfolioService.create_portfolio(user.id, "TestP2")
    MarketService.buy_security(user.id, p.id, "AAPL", 5)
    ok = MarketService.sell_security(user.id, p.id, "AAPL", 2, 200)
    assert ok is True


def test_transaction_logging():
    user = UsersService.get_user_by_username("admin")
    p = PortfolioService.create_portfolio(user.id, "TestP3")
    MarketService.buy_security(user.id, p.id, "AAPL", 1)

    txs = MarketService.get_transactions_for_portfolio(p.id)
    assert len(txs) == 1
    tx = txs[0]
    assert tx.type == "BUY"
    assert tx.quantity == 1
    assert tx.price == 150.0


def test_buy_security_insufficient_balance():
    """
    User with very low balance tries to buy too many shares.
    This should fail and balance should not change.
    """
    UsersService.create_user("Low", "User", "low", "low123", balance=100.0)
    low_user = UsersService.get_user_by_username("low")
    p = PortfolioService.create_portfolio(low_user.id, "LowPort")

    result = MarketService.buy_security(low_user.id, p.id, "AAPL", 10)  # cost 1500 > 100

    # depending on your implementation, this might return None or False
    assert result is None or result is False

    reloaded = UsersService.get_user_by_username("low")
    assert reloaded.balance == 100.0
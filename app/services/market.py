# app/services/market.py

from typing import List, Optional

from app.database import db
from app.domain.orm import (
    User,
    Portfolio,
    Security,
    Investment,
    Transaction,
)


class MarketService:

    @staticmethod
    def _get_security_by_ticker(ticker: str) -> Optional[Security]:
        return db.session.query(Security).filter_by(ticker=ticker).first()

    @staticmethod
    def list_securities() -> List[Security]:
        return db.session.query(Security).order_by(Security.ticker).all()

    @staticmethod
    def buy_security(
        user_id: int,
        portfolio_id: int,
        ticker: str,
        quantity: int,
    ) -> Optional[Investment]:

        if quantity <= 0:
            return None

        session = db.session

        user = session.query(User).filter_by(id=user_id).first()
        portfolio = session.query(Portfolio).filter_by(id=portfolio_id).first()

        if user is None or portfolio is None or portfolio.user_id != user.id:
            return None

        security = MarketService._get_security_by_ticker(ticker)
        if security is None:
            return None

        cost = security.price * quantity
        if user.balance < cost:
            return None

        investment = (
            session.query(Investment)
            .filter_by(
                portfolio_id=portfolio.id,
                security_id=security.id,
            )
            .first()
        )

        if investment is None:
            investment = Investment(
                portfolio_id=portfolio.id,
                security_id=security.id,
                quantity=quantity,
                purchase_price=security.price,
            )
            session.add(investment)
        else:
            old_qty = investment.quantity
            old_price = investment.purchase_price
            new_qty = old_qty + quantity
            avg_price = (old_qty * old_price + quantity * security.price) / new_qty
            investment.quantity = new_qty
            investment.purchase_price = avg_price

        user.balance -= cost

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

    @staticmethod
    def sell_security(
        user_id: int,
        portfolio_id: int,
        ticker: str,
        quantity: int,
        sale_price: float,
    ) -> bool:

        if quantity <= 0 or sale_price <= 0:
            return False

        session = db.session

        user = session.query(User).filter_by(id=user_id).first()
        portfolio = session.query(Portfolio).filter_by(id=portfolio_id).first()

        if user is None or portfolio is None or portfolio.user_id != user.id:
            return False

        security = MarketService._get_security_by_ticker(ticker)
        if security is None:
            return False

        investment = (
            session.query(Investment)
            .filter_by(
                portfolio_id=portfolio.id,
                security_id=security.id,
            )
            .first()
        )
        if investment is None or quantity > investment.quantity:
            return False

        if quantity == investment.quantity:
            session.delete(investment)
        else:
            investment.quantity -= quantity

        proceeds = sale_price * quantity
        user.balance += proceeds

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

    @staticmethod
    def get_transactions_for_user(user_id: int) -> List[Transaction]:
        return (
            db.session.query(Transaction)
            .filter_by(user_id=user_id)
            .order_by(Transaction.timestamp)
            .all()
        )

    @staticmethod
    def get_transactions_for_portfolio(portfolio_id: int) -> List[Transaction]:
        return (
            db.session.query(Transaction)
            .filter_by(portfolio_id=portfolio_id)
            .order_by(Transaction.timestamp)
            .all()
        )

    @staticmethod
    def get_transactions_for_security(security_id: int) -> List[Transaction]:
        return (
            db.session.query(Transaction)
            .filter_by(security_id=security_id)
            .order_by(Transaction.timestamp)
            .all()
        )

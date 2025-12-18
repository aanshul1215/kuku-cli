# app/services/portfolios.py

from typing import List, Optional

from app.database import db
from app.domain.orm import Portfolio, Investment


class PortfolioService:

    @staticmethod
    def create_portfolio(user_id: int, name: str, description: str = "") -> Portfolio:
        session = db.session

        portfolio = Portfolio(
            name=name,
            description=description,
            user_id=user_id,
        )

        session.add(portfolio)
        session.commit()
        session.refresh(portfolio)
        return portfolio

    @staticmethod
    def get_portfolios_for_user(user_id: int) -> List[Portfolio]:
        return (
            db.session.query(Portfolio)
            .filter_by(user_id=user_id)
            .order_by(Portfolio.id)
            .all()
        )

    @staticmethod
    def get_portfolio_by_id(portfolio_id: int) -> Optional[Portfolio]:
        return db.session.query(Portfolio).filter_by(id=portfolio_id).first()

    @staticmethod
    def delete_portfolio(portfolio_id: int) -> bool:
        session = db.session

        portfolio = session.query(Portfolio).filter_by(id=portfolio_id).first()
        if portfolio is None:
            return False

        has_investments = (
            session.query(Investment)
            .filter_by(portfolio_id=portfolio_id)
            .count()
            > 0
        )

        if has_investments:
            return False

        session.delete(portfolio)
        session.commit()
        return True

# app/services/portfolios.py

from typing import List, Optional

from app.db.connections import SessionLocal
from app.domain.orm import Portfolio, Investment


class PortfolioService:
    """
    Service for creating, listing and deleting portfolios.

    Uses very simple SQLAlchemy patterns on purpose
    (beginner-friendly, no fancy abstractions).
    """

    @staticmethod
    def create_portfolio(user_id: int, name: str, description: str = "") -> Portfolio:
        """
        Create a new portfolio for the given user.
        """
        session = SessionLocal()
        try:
            portfolio = Portfolio(
                name=name,
                description=description,
                user_id=user_id,
            )
            session.add(portfolio)
            session.commit()
            session.refresh(portfolio)
            return portfolio
        finally:
            session.close()

    @staticmethod
    def get_portfolios_for_user(user_id: int) -> List[Portfolio]:
        """
        Return all portfolios that belong to a given user.
        """
        session = SessionLocal()
        try:
            return (
                session.query(Portfolio)
                .filter_by(user_id=user_id)
                .order_by(Portfolio.id)
                .all()
            )
        finally:
            session.close()

    @staticmethod
    def get_portfolio_by_id(portfolio_id: int) -> Optional[Portfolio]:
        """
        Return a single portfolio by id, or None if it does not exist.
        """
        session = SessionLocal()
        try:
            return session.query(Portfolio).filter_by(id=portfolio_id).first()
        finally:
            session.close()

    @staticmethod
    def delete_portfolio(portfolio_id: int) -> bool:
        """
        Delete a portfolio if it has no investments.

        Returns:
            True if deleted successfully, False otherwise.
        """
        session = SessionLocal()
        try:
            portfolio = session.query(Portfolio).filter_by(id=portfolio_id).first()
            if portfolio is None:
                return False

            # Check that there are no investments in this portfolio
            has_investments = (
                session.query(Investment)
                .filter_by(portfolio_id=portfolio_id)
                .count()
                > 0
            )
            if has_investments:
                # Caller (CLI) should print a friendly error message
                return False

            session.delete(portfolio)
            session.commit()
            return True
        finally:
            session.close()


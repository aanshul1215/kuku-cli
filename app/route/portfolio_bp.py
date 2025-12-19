from flask import Blueprint, request
from app.services.portfolios import PortfolioService
from app.services.market import MarketService
from app.database import db
from app.domain.orm import Portfolio

portfolio_bp = Blueprint("portfolios", __name__, url_prefix="/portfolios")


@portfolio_bp.route("", methods=["GET"])
def get_all_portfolios():
    portfolios = db.session.query(Portfolio).all()
    return [
        {
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "user_id": p.user_id,
        }
        for p in portfolios
    ], 200


@portfolio_bp.route("/<int:portfolio_id>", methods=["GET"])
def get_portfolio_by_id(portfolio_id):
    p = db.session.get(Portfolio, portfolio_id)
    if not p:
        return {"error": "Portfolio not found"}, 404

    return {
        "id": p.id,
        "name": p.name,
        "description": p.description,
        "user_id": p.user_id,
    }, 200


@portfolio_bp.route("", methods=["POST"])
def create_portfolio():
    data = request.get_json()
    portfolio = PortfolioService.create_portfolio(
        user_id=data.get("user_id"),
        name=data.get("name"),
        description=data.get("description", ""),
    )
    return {"message": "Portfolio created", "portfolio_id": portfolio.id}, 201


@portfolio_bp.route("/<int:portfolio_id>", methods=["DELETE"])
def delete_portfolio(portfolio_id):
    ok = PortfolioService.delete_portfolio(portfolio_id)
    if not ok:
        return {"error": "Portfolio cannot be deleted"}, 400
    return {"message": "Portfolio deleted"}, 200


@portfolio_bp.route("/<int:portfolio_id>/buy", methods=["POST"])
def add_security(portfolio_id):
    data = request.get_json()
    investment = MarketService.buy_security(
        user_id=data.get("user_id"),
        portfolio_id=portfolio_id,
        ticker=data.get("ticker"),
        quantity=data.get("quantity"),
    )
    if not investment:
        return {"error": "Buy failed"}, 400
    return {"message": "Security added"}, 201


@portfolio_bp.route("/<int:portfolio_id>/harvest", methods=["POST"])
def harvest_security(portfolio_id):
    data = request.get_json()
    ok = MarketService.sell_security(
        user_id=data.get("user_id"),
        portfolio_id=portfolio_id,
        ticker=data.get("ticker"),
        quantity=data.get("quantity"),
        sale_price=data.get("sale_price"),
    )
    if not ok:
        return {"error": "Harvest failed"}, 400
    return {"message": "Security sold"}, 200

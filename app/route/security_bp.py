from flask import Blueprint
from app.services.market import MarketService

security_bp = Blueprint("securities", __name__, url_prefix="/securities")


@security_bp.route("", methods=["GET"])
def get_securities():
    securities = MarketService.list_securities()
    return [
        {
            "id": s.id,
            "ticker": s.ticker,
            "issuer": s.issuer,
            "price": s.price,
        }
        for s in securities
    ], 200

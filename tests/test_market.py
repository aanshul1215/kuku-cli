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
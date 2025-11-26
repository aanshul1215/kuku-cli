# tests/test_market_extra.py

from app.services.market import MarketService
from app.services.users import UsersService
from app.services.portfolios import PortfolioService


def test_buy_invalid_user():
    # user id 9999 should not exist in the test DB
    result = MarketService.buy_security(9999, 1, "AAPL", 1)
    # service should handle this gracefully and not crash
    assert result is None or result is False


def test_buy_invalid_price_branch():
    # pick any existing user from the test DB (usually admin)
    users = UsersService.get_all_users()
    assert users  # just to be safe
    user = users[0]

    # create a portfolio for this user
    portfolio = PortfolioService.create_portfolio(user.id, "BadPrice")

    # try to buy with a negative price to hit the validation branch
    result = MarketService.buy_security(user.id, portfolio.id, "AAPL", -10)

    # service should reject this buy and not crash
    assert result is None or result is False


def test_sell_invalid_price():
    # pick any existing user
    users = UsersService.get_all_users()
    assert users
    user = users[0]

    # create a portfolio and buy a small position first
    portfolio = PortfolioService.create_portfolio(user.id, "BadSellPrice")
    MarketService.buy_security(user.id, portfolio.id, "AAPL", 1)

    # now try to sell with a negative price
    ok = MarketService.sell_security(user.id, portfolio.id, "AAPL", 1, -100)

    # service should reject this sell
    assert ok is False


def test_get_transactions_for_user_returns_list():
    # just check that the function returns a list for a valid user
    users = UsersService.get_all_users()
    assert users
    user = users[0]

    txs = MarketService.get_transactions_for_user(user.id)

    # we don't assume empty or non-empty here, only that it works
    assert isinstance(txs, list)


def test_get_tx_for_security_invalid():
    # invalid security id should simply return an empty list
    txs = MarketService.get_transactions_for_security(9999)
    assert txs == []


def test_get_tx_for_portfolio_invalid():
    # invalid portfolio id should simply return an empty list
    txs = MarketService.get_transactions_for_portfolio(9999)
    assert txs == []
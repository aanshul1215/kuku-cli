from app.services.users import UsersService
from app.services.portfolios import PortfolioService
from app.services.market import MarketService


def test_create_portfolio():
    user = UsersService.get_user_by_username("admin")
    p = PortfolioService.create_portfolio(user.id, "MyPort", "Test desc")
    assert p.name == "MyPort"
    assert p.user_id == user.id


def test_list_portfolios():
    user = UsersService.get_user_by_username("admin")
    PortfolioService.create_portfolio(user.id, "P1")
    PortfolioService.create_portfolio(user.id, "P2")
    portfolios = PortfolioService.get_portfolios_for_user(user.id)
    assert len(portfolios) >= 2


def test_delete_empty_portfolio():
    user = UsersService.get_user_by_username("admin")
    p = PortfolioService.create_portfolio(user.id, "DeleteMe")
    ok = PortfolioService.delete_portfolio(p.id)
    assert ok is True


def test_delete_nonexistent_portfolio_returns_false():
    # portfolio id that does not exist
    ok = PortfolioService.delete_portfolio(9999)
    assert ok is False


def test_delete_portfolio_with_investments_fails():
    user = UsersService.get_user_by_username("admin")
    p = PortfolioService.create_portfolio(user.id, "InvestPort")

    # buy into this portfolio so it has holdings
    MarketService.buy_security(user.id, p.id, "AAPL", 1)

    ok = PortfolioService.delete_portfolio(p.id)
    # should fail because portfolio has investments
    assert ok is False
import db
from app.cli.console import ConsoleUI
from app.domain.errors import DomainError, AuthError, NotFound
from app.services.auth import AuthService
from app.services.users import UsersService
from app.services.portfolios import PortfoliosService


def run_app() -> None:
    """Entry point for the CLI application."""
    db.seed_data()

    ui = ConsoleUI()
    auth = AuthService()
    users_service = UsersService()
    ports_service = PortfoliosService()

    while True:
        try:
            if not auth.current_user():
                _login_menu(ui, auth)
            else:
                _main_menu(ui, auth, users_service, ports_service)
        except (DomainError, AuthError, NotFound) as e:
            ui.error(str(e))
            ui.pause()
        except KeyboardInterrupt:
            ui.error("Interrupted. Use the menu to exit.")
            ui.pause()


# ---------- LOGIN MENU ----------

def _login_menu(ui: ConsoleUI, auth: AuthService) -> None:
    ui.title("Login Menu")
    ui.palette("Options", "1) Login\n2) Exit")

    choice = ui.ask("Enter choice").strip()
    if choice == "1":
        username = ui.ask("Username")
        password = ui.ask_password("Password")
        try:
            auth.login(username, password)
            ui.ok("Login successful.")
        except AuthError as e:
            ui.error(str(e))
        ui.pause()
    elif choice == "2":
        ui.ok("Goodbye!")
        raise SystemExit
    else:
        ui.warn("Invalid option. Please try again.")
        ui.pause()


# ---------- MAIN MENU ----------

def _main_menu(
    ui: ConsoleUI,
    auth: AuthService,
    users_service: UsersService,
    ports_service: PortfoliosService,
) -> None:
    user = auth.current_user()
    assert user is not None  # for type checker

    ui.title(f"Main Menu (Logged in as: {user.username})")
    ui.palette("Options", "1) Manage Users\n2) Manage Portfolios\n3) Marketplace\n4) Logout")
    choice = ui.ask("Enter choice").strip()

    if choice == "1":
        if not user.is_admin:
            ui.error("You are not authorized to manage users.")
            ui.pause()
        else:
            _manage_users_menu(ui, users_service)
    elif choice == "2":
        _manage_portfolios_menu(ui, ports_service, user.username)
    elif choice == "3":
        _marketplace_menu(ui, ports_service, user.username)
    elif choice == "4":
        auth.logout()
        ui.ok("Logged out.")
        ui.pause()
    else:
        ui.warn("Invalid option.")
        ui.pause()


# ---------- MANAGE USERS ----------

def _manage_users_menu(ui: ConsoleUI, users_service: UsersService) -> None:
    while True:
        ui.title("Manage Users")
        ui.palette(
            "Options",
            "1) View users\n2) Add user\n3) Delete user\n4) Back to main menu",
        )
        choice = ui.ask("Enter choice").strip()

        if choice == "1":
            users = users_service.list_users()
            if not users:
                ui.warn("No users found.")
            else:
                rows = [
                    [
                        u.username,
                        u.first_name,
                        u.last_name,
                        f"{u.balance:.2f}",
                        "Yes" if u.is_admin else "No",
                    ]
                    for u in users
                ]
                ui.table(
                    "Users",
                    ["Username", "First name", "Last name", "Balance", "Admin"],
                    rows,
                )
            ui.pause()

        elif choice == "2":
            first = ui.ask("First name")
            last = ui.ask("Last name")
            username = ui.ask("Username")
            password = ui.ask_password("Password")
            bal_str = ui.ask("Initial balance")
            admin_flag = ui.ask("Is admin? (y/n)").strip().lower() == "y"
            try:
                balance = float(bal_str)
                if balance < 0:
                    raise DomainError("Balance cannot be negative.")
                users_service.create_user(
                    first, last, username, password, balance, admin_flag
                )
                ui.ok("User created.")
            except ValueError:
                ui.error("Balance must be a number.")
            ui.pause()

        elif choice == "3":
            username = ui.ask("Username to delete")
            try:
                users_service.delete_user(username)
                ui.ok("User deleted.")
            except (DomainError, NotFound) as e:
                ui.error(str(e))
            ui.pause()

        elif choice == "4":
            return
        else:
            ui.warn("Invalid option.")
            ui.pause()


# ---------- MANAGE PORTFOLIOS ----------

def _manage_portfolios_menu(
    ui: ConsoleUI,
    ports_service: PortfoliosService,
    username: str,
) -> None:
    while True:
        ui.title("Manage Portfolios")
        ui.palette(
            "Options",
            "1) View portfolios\n2) Create portfolio\n3) Delete portfolio\n4) Harvest investment\n5) Back to main menu",
        )
        choice = ui.ask("Enter choice").strip()

        if choice == "1":
            ports = ports_service.list_for_user(username)
            if not ports:
                ui.warn("You have no portfolios.")
            else:
                rows = [[p.id, p.name, p.description] for p in ports]
                ui.table("Your portfolios", ["Id", "Name", "Description"], rows)
            ui.pause()

        elif choice == "2":
            name = ui.ask("Portfolio name")
            desc = ui.ask("Portfolio description")
            ports_service.create_portfolio(username, name, desc)
            ui.ok("Portfolio created.")
            ui.pause()

        elif choice == "3":
            pid_str = ui.ask("Portfolio id to delete")
            try:
                pid = int(pid_str)
                ports_service.delete_portfolio(username, pid)
                ui.ok("Portfolio deleted.")
            except ValueError:
                ui.error("Portfolio id must be an integer.")
            ui.pause()

        elif choice == "4":
            pid_str = ui.ask("Portfolio id")
            ticker = ui.ask("Ticker").upper()
            qty_str = ui.ask("Quantity to sell")
            price_str = ui.ask("Sale price per share")
            try:
                pid = int(pid_str)
                qty = int(qty_str)
                price = float(price_str)
                ports_service.harvest_investment(username, pid, ticker, qty, price)
                ui.ok("Investment harvested.")
            except ValueError:
                ui.error("Portfolio id, quantity and price must be numeric.")
            ui.pause()

        elif choice == "5":
            return
        else:
            ui.warn("Invalid option.")
            ui.pause()


# ---------- MARKETPLACE ----------

def _marketplace_menu(
    ui: ConsoleUI,
    ports_service: PortfoliosService,
    username: str,
) -> None:
    while True:
        ui.title("Marketplace")
        ui.palette(
            "Options",
            "1) View securities\n2) Place buy order\n3) Back to main menu"
        )
        choice = ui.ask("Enter choice").strip()

        if choice == "1":
            if not db.securities:
                ui.warn("No securities configured.")
            else:
                rows = [
                    [s.ticker, s.issuer, f"{s.price:.2f}"]
                    for s in db.securities.values()
                ]
                ui.table("Securities", ["Ticker", "Issuer", "Price"], rows)
            ui.pause()

        elif choice == "2":
            pid_str = ui.ask("Portfolio id")
            ticker = ui.ask("Ticker").upper()
            qty_str = ui.ask("Quantity to buy")
            try:
                pid = int(pid_str)
                qty = int(qty_str)
                ports_service.buy_security(username, pid, ticker, qty)
                ui.ok("Buy order executed.")
            except ValueError:
                ui.error("Portfolio id and quantity must be numeric.")
            ui.pause()

        elif choice == "3":
            return
        else:
            ui.warn("Invalid option.")
            ui.pause()

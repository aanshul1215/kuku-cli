# app/cli/main.py

from typing import Optional

from rich.console import Console
from rich.table import Table

from app.domain.errors import AuthError
from app.services.auth import AuthService
from app.services.users import UsersService
from app.services.portfolios import PortfolioService
from app.services.market import MarketService

console = Console()


# ---------- small input helpers ----------

def read_int(prompt: str) -> Optional[int]:
    try:
        return int(input(prompt))
    except ValueError:
        console.print("[red]Please enter a valid integer.[/red]")
        return None


def read_float(prompt: str) -> Optional[float]:
    try:
        return float(input(prompt))
    except ValueError:
        console.print("[red]Please enter a valid number.[/red]")
        return None


# ---------- login menu ----------

def login_menu() -> None:
    while True:
        console.print("\n[bold cyan]Login Menu[/bold cyan]")
        console.print("1) Login")
        console.print("2) Exit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            username = input("Username: ").strip()
            password = input("Password: ").strip()
            try:
                user = AuthService.login(username, password)
                console.print(f"[green]Welcome, {user.first_name}![/green]")
                main_menu()
            except AuthError as e:
                console.print(f"[red]{e}[/red]")
        elif choice == "2":
            console.print("[yellow]Goodbye![/yellow]")
            break
        else:
            console.print("[red]Invalid option.[/red]")


# ---------- main menu ----------

def main_menu() -> None:
    while True:
        try:
            user = AuthService.get_current_user()
        except AuthError:
            return

        console.print("\n[bold cyan]Main Menu[/bold cyan]")
        console.print("1) Manage Users (admin only)")
        console.print("2) Manage Portfolios")
        console.print("3) Marketplace")
        console.print("4) View Transactions")
        console.print("5) Logout")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            if user.is_admin:
                manage_users_menu()
            else:
                console.print("[red]You are not an admin.[/red]")
        elif choice == "2":
            manage_portfolios_menu()
        elif choice == "3":
            marketplace_menu()
        elif choice == "4":
            transactions_menu()
        elif choice == "5":
            AuthService.logout()
            console.print("[yellow]Logged out.[/yellow]")
            return
        else:
            console.print("[red]Invalid option.[/red]")


# ---------- manage users (admin) ----------

def manage_users_menu() -> None:
    while True:
        console.print("\n[bold magenta]Manage Users[/bold magenta]")
        console.print("1) View users")
        console.print("2) Add user")
        console.print("3) Delete user")
        console.print("4) Back to main menu")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            users = UsersService.get_all_users()
            table = Table(title="Users")
            table.add_column("ID")
            table.add_column("Username")
            table.add_column("First Name")
            table.add_column("Last Name")
            table.add_column("Balance")
            table.add_column("Admin?")

            for u in users:
                table.add_row(
                    str(u.id),
                    u.username,
                    u.first_name,
                    u.last_name,
                    f"{u.balance:.2f}",
                    "Yes" if u.is_admin else "No",
                )

            console.print(table)

        elif choice == "2":
            first = input("First name: ").strip()
            last = input("Last name: ").strip()
            username = input("Username: ").strip()
            password = input("Password: ").strip()
            bal = read_float("Initial balance: ")
            if bal is None:
                continue
            is_admin_input = input("Is admin? (y/n): ").strip().lower()
            is_admin = is_admin_input == "y"

            user = UsersService.create_user(first, last, username, password, bal, is_admin)
            if user is None:
                console.print("[red]Username already exists.[/red]")
            else:
                console.print("[green]User created.[/green]")

        elif choice == "3":
            username = input("Username to delete: ").strip()
            user = UsersService.get_user_by_username(username)
            if not user:
                console.print("[red]User not found.[/red]")
                continue

            # cannot delete if user has portfolios
            portfolios = PortfolioService.get_portfolios_for_user(user.id)
            if portfolios:
                console.print(
                    "[red]User has portfolios. Delete/empty portfolios before deleting user.[/red]"
                )
                continue

            # simple delete using SQLAlchemy directly
            from app.db.connections import SessionLocal
            session = SessionLocal()
            try:
                u = session.query(type(user)).filter_by(id=user.id).first()
                if u:
                    session.delete(u)
                    session.commit()
                    console.print("[green]User deleted.[/green]")
                else:
                    console.print("[red]User not found in DB.[/red]")
            finally:
                session.close()

        elif choice == "4":
            return
        else:
            console.print("[red]Invalid option.[/red]")


# ---------- manage portfolios ----------

def manage_portfolios_menu() -> None:
    try:
        user = AuthService.get_current_user()
    except AuthError:
        console.print("[red]You must be logged in.[/red]")
        return

    while True:
        console.print("\n[bold magenta]Manage Portfolios[/bold magenta]")
        console.print("1) View my portfolios")
        console.print("2) Create portfolio")
        console.print("3) Delete portfolio")
        console.print("4) Back to main menu")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            portfolios = PortfolioService.get_portfolios_for_user(user.id)
            if not portfolios:
                console.print("[yellow]You have no portfolios.[/yellow]")
                continue

            table = Table(title="My Portfolios")
            table.add_column("ID")
            table.add_column("Name")
            table.add_column("Description")
            for p in portfolios:
                table.add_row(str(p.id), p.name, p.description or "")
            console.print(table)

        elif choice == "2":
            name = input("Portfolio name: ").strip()
            desc = input("Description (optional): ").strip()
            p = PortfolioService.create_portfolio(user.id, name, desc)
            console.print(f"[green]Created portfolio with id {p.id}.[/green]")

        elif choice == "3":
            pid = read_int("Portfolio id to delete: ")
            if pid is None:
                continue
            ok = PortfolioService.delete_portfolio(pid)
            if ok:
                console.print("[green]Portfolio deleted.[/green]")
            else:
                console.print(
                    "[red]Delete failed. Check that portfolio exists and has no investments.[/red]"
                )

        elif choice == "4":
            return
        else:
            console.print("[red]Invalid option.[/red]")


# ---------- marketplace (buy / sell) ----------

def marketplace_menu() -> None:
    try:
        user = AuthService.get_current_user()
    except AuthError:
        console.print("[red]You must be logged in.[/red]")
        return

    while True:
        console.print("\n[bold magenta]Marketplace[/bold magenta]")
        console.print("1) View securities")
        console.print("2) Buy security")
        console.print("3) Sell security")
        console.print("4) Back to main menu")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            secs = MarketService.list_securities()
            table = Table(title="Securities")
            table.add_column("Ticker")
            table.add_column("Issuer")
            table.add_column("Price")
            for s in secs:
                table.add_row(s.ticker, s.issuer, f"{s.price:.2f}")
            console.print(table)

        elif choice == "2":
            pid = read_int("Portfolio id to buy into: ")
            if pid is None:
                continue
            ticker = input("Ticker: ").strip().upper()
            qty = read_int("Quantity: ")
            if qty is None:
                continue

            inv = MarketService.buy_security(user.id, pid, ticker, qty)
            if inv is None:
                console.print(
                    "[red]Buy failed. Check portfolio, ticker, and your balance.[/red]"
                )
            else:
                console.print(
                    f"[green]Bought {qty} {ticker}. New quantity: {inv.quantity}[/green]"
                )

        elif choice == "3":
            pid = read_int("Portfolio id to sell from: ")
            if pid is None:
                continue
            ticker = input("Ticker: ").strip().upper()
            qty = read_int("Quantity to sell: ")
            if qty is None:
                continue
            price = read_float("Sale price: ")
            if price is None:
                continue

            ok = MarketService.sell_security(user.id, pid, ticker, qty, price)
            if ok:
                console.print("[green]Sell completed.[/green]")
            else:
                console.print(
                    "[red]Sell failed. Check portfolio, ticker, quantity and ownership.[/red]"
                )

        elif choice == "4":
            return
        else:
            console.print("[red]Invalid option.[/red]")


# ---------- transactions menu ----------

def transactions_menu() -> None:
    try:
        user = AuthService.get_current_user()
    except AuthError:
        console.print("[red]You must be logged in.[/red]")
        return

    while True:
        console.print("\n[bold magenta]Transactions[/bold magenta]")
        console.print("1) View my transactions")
        console.print("2) View transactions for a portfolio")
        console.print("3) View transactions for a security (ticker)")
        console.print("4) Back to main menu")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            txs = MarketService.get_transactions_for_user(user.id)
            _print_transactions_table(txs)

        elif choice == "2":
            pid = read_int("Portfolio id: ")
            if pid is None:
                continue
            txs = MarketService.get_transactions_for_portfolio(pid)
            _print_transactions_table(txs)

        elif choice == "3":
            ticker = input("Ticker: ").strip().upper()
            # find security id by ticker
            secs = MarketService.list_securities()
            sec = next((s for s in secs if s.ticker == ticker), None)
            if not sec:
                console.print("[red]Security not found.[/red]")
                continue
            txs = MarketService.get_transactions_for_security(sec.id)
            _print_transactions_table(txs)

        elif choice == "4":
            return
        else:
            console.print("[red]Invalid option.[/red]")


def _print_transactions_table(txs) -> None:
    if not txs:
        console.print("[yellow]No transactions found.[/yellow]")
        return

    table = Table(title="Transactions")
    table.add_column("ID")
    table.add_column("Time")
    table.add_column("Type")
    table.add_column("Quantity")
    table.add_column("Price")
    table.add_column("User ID")
    table.add_column("Portfolio ID")
    table.add_column("Security ID")

    for t in txs:
        table.add_row(
            str(t.id),
            t.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            t.type,
            str(t.quantity),
            f"{t.price:.2f}",
            str(t.user_id),
            str(t.portfolio_id),
            str(t.security_id),
        )

    console.print(table)


# ---------- entry point used by root main.py ----------

def run_app() -> None:
    login_menu()
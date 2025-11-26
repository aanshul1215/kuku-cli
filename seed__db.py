from app.db.session import get_session
from app.domain.orm import User, Security

def seed():
    session = get_session()

    # --- Seed admin user ---
    admin = session.query(User).filter_by(username="admin").first()
    if not admin:
        admin = User(
            first_name="Admin",
            last_name="User",
            username="admin",
            password="admin123",  # simple password, OK for assignment
            balance=100000.0,
            is_admin=True
        )
        session.add(admin)

    # --- Seed some securities ---
    default_securities = [
        ("AAPL", "Apple", 150.0),
        ("MSFT", "Microsoft", 300.0),
        ("TSLA", "Tesla", 200.0)
    ]

    for ticker, issuer, price in default_securities:
        if not session.query(Security).filter_by(ticker=ticker).first():
            sec = Security(ticker=ticker, issuer=issuer, price=price)
            session.add(sec)

    session.commit()
    session.close()
    print("Seeding completed.")

if __name__ == "__main__":
    seed()

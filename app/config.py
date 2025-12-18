class Config:
    DEBUG = True

    SQLALCHEMY_DATABASE_URI = (
        "mysql+pymysql://user:password@localhost:3306/database_name"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

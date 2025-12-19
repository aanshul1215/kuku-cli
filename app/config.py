class Config:
    DEBUG = True

    SQLALCHEMY_DATABASE_URI = ("mysql+pymysql://kuku_user:kuku_pass@localhost:3306/kuku_cli_db")

    SQLALCHEMY_TRACK_MODIFICATIONS = False

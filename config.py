import os
from dotenv import load_dotenv
from sqlalchemy import URL

load_dotenv()


class Config:

    SECRET_KEY = os.getenv("SECRET_KEY")

    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY environment variable is missing.")

    db_ssl = os.getenv("DB_SSL", "false").lower() == "true"

    db_query = {}

    if db_ssl:
        db_query = {
            "ssl_verify_cert": "true",
            "ssl_verify_identity": "true"
        }

    SQLALCHEMY_DATABASE_URI = URL.create(
        drivername="mysql+pymysql",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME"),
        query=db_query
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_recycle": 300,
        "pool_pre_ping": True
    }
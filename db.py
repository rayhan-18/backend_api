import pymysql
from flask import g

from config import Config


def get_db():
    if "db" not in g:
        g.db = pymysql.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True,
        )
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query_all(sql: str, params=()) -> list[dict]:
    with get_db().cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def query_one(sql: str, params=()) -> dict | None:
    with get_db().cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchone()


def execute(sql: str, params=()) -> int:
    with get_db().cursor() as cur:
        cur.execute(sql, params)
        return cur.lastrowid or cur.rowcount


def execute_many(sql: str, rows: list) -> int:
    if not rows:
        return 0
    with get_db().cursor() as cur:
        return cur.executemany(sql, rows)

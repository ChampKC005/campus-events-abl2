import os

import mysql.connector
from dotenv import load_dotenv
from flask import g

load_dotenv()


def connect():
    socket = os.getenv("DB_SOCKET", "/tmp/mysql.sock")
    transport = {"unix_socket": socket} if socket else {
        "host": os.getenv("DB_HOST", "127.0.0.1"),
        "port": int(os.getenv("DB_PORT", "3306")),
    }
    return mysql.connector.connect(
        database="college_event_db", user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""), **transport,
    )


def connection():
    if "mysql" not in g:
        g.mysql = connect()
    return g.mysql


def close(_error=None):
    db = g.pop("mysql", None)
    if db:
        db.close()


def execute(sql, params=()):
    with connection().cursor(buffered=True, dictionary=True) as cursor:
        cursor.execute(sql, params)
        rows = cursor.fetchall() if cursor.with_rows else []
        return cursor.column_names, rows

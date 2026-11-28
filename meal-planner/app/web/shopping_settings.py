import json
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, abort, jsonify, request


SETTING_TYPES = {
    "shopping-context": dict,
    "shopping-rules": str,
    "shopping-links": dict,
    "preferences-store": str,
}


def register_shopping_settings(app: Flask, database: Path) -> None:
    def connect() -> sqlite3.Connection:
        database.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(database)
        connection.execute("CREATE TABLE IF NOT EXISTS settings (name TEXT PRIMARY KEY, value TEXT NOT NULL)")
        return connection

    @app.get("/api/shopping-settings")
    def shopping_settings():
        with closing(connect()) as connection:
            rows = connection.execute("SELECT name, value FROM settings").fetchall()
        response = jsonify({name: json.loads(value) for name, value in rows})
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.put("/api/shopping-settings/<name>")
    def save_shopping_setting(name: str):
        payload = request.get_json()
        if (name not in SETTING_TYPES or not isinstance(payload, dict)
                or not isinstance(payload.get("value"), SETTING_TYPES[name])):
            abort(400)
        value = json.dumps(payload["value"], ensure_ascii=False)
        statement = "INSERT OR REPLACE INTO settings (name, value) VALUES (?, ?)"
        if request.args.get("import") == "1":
            statement = "INSERT OR IGNORE INTO settings (name, value) VALUES (?, ?)"
        with closing(connect()) as connection, connection:
            connection.execute(statement, (name, value))
            saved = connection.execute("SELECT value FROM settings WHERE name = ?", (name,)).fetchone()[0]
        return jsonify(value=json.loads(saved))

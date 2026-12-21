"""REST API: скорочення посилань, перенаправлення, статистика."""
import os

from flask import Flask, g, jsonify, redirect, request

from shortener import codes, storage

MAX_ATTEMPTS = 10


def link_to_dict(link, base_url):
    return {
        "code": link["code"],
        "short_url": f"{base_url}/{link['code']}",
        "url": link["url"],
        "created_at": link["created_at"],
        "expires_at": link["expires_at"],
        "clicks": link["clicks"],
    }


def error(message, status):
    return jsonify({"error": message}), status


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path or os.environ.get("SHORTENER_DB", "shortener.db")
    storage.connect(app.config["DB_PATH"]).close()

    def db():
        if "db" not in g:
            g.db = storage.connect(app.config["DB_PATH"])
        return g.db

    @app.teardown_appcontext
    def close_db(_):
        conn = g.pop("db", None)
        if conn is not None:
            conn.close()

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"})

    @app.post("/api/shorten")
    def shorten():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return error("Тіло запиту має бути JSON-об'єктом", 400)
        url = data.get("url")
        if not codes.is_valid_url(url):
            return error("Некоректний URL: потрібна адреса http або https", 400)

        days = data.get("expires_in_days")
        if days is not None and (not isinstance(days, int) or isinstance(days, bool) or days <= 0):
            return error("expires_in_days має бути додатним цілим числом", 400)

        custom = data.get("custom_code")
        if custom is not None:
            if not codes.is_valid_custom_code(custom):
                return error("Некоректний custom_code: 3-32 символи (літери, цифри, _ та -)", 400)
            try:
                link = storage.add_link(db(), custom, url, days)
            except storage.CodeExistsError:
                return error("Такий код уже зайнятий", 409)
        else:
            link = None
            for _ in range(MAX_ATTEMPTS):
                try:
                    link = storage.add_link(db(), codes.generate_code(), url, days)
                    break
                except storage.CodeExistsError:
                    continue
            if link is None:
                return error("Не вдалося згенерувати унікальний код", 500)
        return jsonify(link_to_dict(link, request.host_url.rstrip("/"))), 201

    @app.get("/api/links")
    def links():
        try:
            limit = min(int(request.args.get("limit", 50)), 100)
            offset = max(int(request.args.get("offset", 0)), 0)
        except ValueError:
            return error("limit та offset мають бути числами", 400)
        base = request.host_url.rstrip("/")
        return jsonify([link_to_dict(row, base) for row in storage.list_links(db(), limit, offset)])

    @app.get("/api/links/<code>")
    def link_stats(code):
        link = storage.get_link(db(), code)
        if link is None:
            return error("Посилання не знайдено", 404)
        return jsonify(link_to_dict(link, request.host_url.rstrip("/")))

    @app.delete("/api/links/<code>")
    def remove(code):
        if not storage.delete_link(db(), code):
            return error("Посилання не знайдено", 404)
        return "", 204

    @app.get("/<code>")
    def follow(code):
        link = storage.get_link(db(), code)
        if link is None:
            return error("Посилання не знайдено", 404)
        if storage.is_expired(link):
            return error("Термін дії посилання минув", 410)
        storage.register_click(db(), code)
        return redirect(link["url"], code=302)

    return app


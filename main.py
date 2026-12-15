import datetime
import os

from flask import Flask, redirect, render_template, request, url_for, make_response
from flask_jwt_extended import (
    JWTManager, create_access_token, create_refresh_token,
    jwt_required, get_jwt_identity, set_access_cookies,
    set_refresh_cookies, unset_jwt_cookies
)

from database_manager import *

app = Flask(__name__)

with open('secret.txt') as f:
    secret = f.read().strip()

app.config["JWT_SECRET_KEY"] = secret
app.config["JWT_TOKEN_LOCATION"] = ["cookies"]
app.config["JWT_COOKIE_SECURE"] = True
app.config["JWT_COOKIE_CSRF_PROTECT"] = True
app.config["JWT_ACCESS_COOKIE_NAME"] = "access_token_cookie"
app.config["JWT_COOKIE_SAMESITE"] = "Lax"

jwt = JWTManager(app)

@app.route("/")
def index():
    success_register = request.args.get("registered")
    return render_template("index.html", success_register=success_register)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")
    else:
        username = request.form["username"]
        password = request.form["password"]
        password_repeat = request.form["password-repeat"]
        email = request.form["email"]

        if password != password_repeat:
            return render_template("register.html", error="Пароли не совпадают")
        else:
            if (e := register_user(username, password, email)) is None:
                return redirect(url_for("index", registered="true"))
            else:
                return render_template("register.html", error=e)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")
    else:
        username = request.form["username"]
        password = request.form["password"]
        remember = request.form.get("checkbox", "no")

        if (o := auth_user(username, password))["success"]:
            resp = make_response(redirect("/chat"))

            if remember == "on":
                delta = datetime.timedelta(days=1)
            else:
                delta = datetime.timedelta(hours=1)

            access_token = create_access_token(
                identity=username,
                expires_delta=delta
            )
            refresh_token = create_refresh_token(identity=username)

            set_access_cookies(resp, access_token,  max_age=int(delta.total_seconds()))
            set_refresh_cookies(resp, refresh_token)

            return resp
        else:
            return render_template("login.html", error=o["message"])


@app.route("/chat", methods=["GET"])
@jwt_required()
def chat():
    return render_template("chat.j2", messages=[
        {"sender": "Salmon228", "text": "Hello!", "send_time": "19:00"},
        {"sender": "Glases_11", "text": "Hi!", "send_time": "19:01"}
    ], username=get_jwt_identity(), chats=[
        {"name": "Super Group", "messages": [
            {"sender": "Salmon228", "text": "Hello!", "send_time": "19:00"},
            {"sender": "Glases_11", "text": "Hi!", "send_time": "19:01"}
        ]}
    ])


if __name__ == "__main__":
    if not os.path.exists("./database.db"):
        create_database()

    app.run(host="127.0.0.1", port=5000, debug=True)

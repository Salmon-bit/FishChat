import os

from flask import Flask, redirect, render_template, request, url_for

from database_manager import *

app = Flask(__name__)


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
        remeber = request.form["checkbox"]

        if (o := auth_user(username, password))["success"]:
            if remeber == "true":
                ...  # Save creditionals

            return app.redirect("/chat")
        else:
            return render_template("login.html", error=o["message"])


@app.route("/chat", methods=["GET"])
def chat():
    return render_template("chat.j2")


if __name__ == "__main__":
    if not os.path.exists("./database.db"):
        create_database()

    app.run(host="127.0.0.1", port=5000, debug=True)

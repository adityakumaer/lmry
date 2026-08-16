from flask import Flask, redirect, render_template, request, session, flash
from functools import wraps
import os
import random
import string
from werkzeug.security import generate_password_hash, check_password_hash
from models import (
    insert_url,
    get_url,
    increment_visit_count,
    get_all_urls,
    delete_url,
    create_user,
    get_user_by_email,
    get_user_by_username
)
from dotenv import load_dotenv


app = Flask(__name__)

load_dotenv()
app.secret_key = os.getenv("secret_key")


def generate_short_code(length=6):
    return "".join(
        random.choices(string.ascii_letters + string.digits, k=length))



def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            flash("Please login first.", "error")
            return redirect("/login")
        return function(*args, **kwargs)
    return wrapper



@app.route("/", methods=["GET", "POST"])
@login_required
def index():
    if request.method == "POST":
        original_url = request.form["url"]
        short_code = generate_short_code()
        insert_url(
            original_url,
            short_code,
            session["user_id"])
        flash("URL shortened successfully!", "success")
        return redirect("/")
    all_urls = get_all_urls(session["user_id"])
    return render_template("index.html", all_urls=all_urls)



@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect("/")
    
    if request.method == "POST":
        username = request.form["username"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if not username or not email or not password:
            flash("All fields are required.", "error")
            return redirect("/register")

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect("/register")

        if len(password) < 6:
            flash(
                "Password must contain at least 6 characters.",
                "error")
            return redirect("/register")

        existing_username = get_user_by_username(username)

        if existing_username:
            flash("Username already exists.", "error")
            return redirect("/register")

        existing_email = get_user_by_email(email)

        if existing_email:
            flash("Email already registered.", "error")
            return redirect("/register")

        hashed_password = generate_password_hash(password)

        create_user(
            username,
            email,
            hashed_password)

        flash(
            "Account created successfully. Please login.",
            "success")
        return redirect("/login")
    return render_template("register.html")



@app.route("/login", methods=["GET", "POST"])
def login():

    if "user_id" in session:
        return redirect("/")

    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        user = get_user_by_email(email)

        if user is None:
            flash("Invalid email or password.", "error")
            return redirect("/login")

        if not check_password_hash(user[3], password):
            flash("Invalid email or password.", "error")
            return redirect("/login")

        session["user_id"] = user[0]
        session["username"] = user[1]
        session["email"] = user[2]

        flash("Welcome back!", "success")

        return redirect("/")

    return render_template("login.html")



@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect("/login")



@app.route("/<short_code>")
def redirect_url(short_code):
    url_data = get_url(short_code)
    if url_data:
        increment_visit_count(short_code)
        return redirect(url_data[2])
    return "Short URL not found", 404



@app.route("/delete/<short_code>", methods=["POST"])
@login_required
def delete_short_url(short_code):
    delete_url(short_code, session["user_id"])
    flash("URL deleted successfully.", "success")
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
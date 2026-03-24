import sys
sys.stdout.reconfigure(encoding='utf-8')

from flask import Flask, render_template, request, redirect, url_for, session, send_file, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from database import mysql, init_app, init_db, create_user, get_user_by_email, save_search, get_user_searches
from scraper import scraper_liste, sauvegarder_csv
from config import SECRET_KEY
import os, re

app = Flask(__name__)
app.secret_key = SECRET_KEY
init_app(app)

def valid_email(e):
    return re.match(r"[^@]+@[^@]+\.[^@]+", e)

@app.before_request
def setup():
    if not hasattr(app, '_db_initialized'):
        init_db()
        app._db_initialized = True

@app.route("/")
def home():
    return redirect(url_for("login"))

@app.route("/login", methods=["GET","POST"])
def login():
    error = None
    if request.method == "POST":
        email    = request.form.get("email","").strip().lower()
        password = request.form.get("password","")
        user = get_user_by_email(email)
        if user and check_password_hash(user["password"], password):
            session["user_id"]    = user["id"]
            session["user_name"]  = user["username"]
            session["user_email"] = user["email"]
            return redirect(url_for("search"))
        error = "identifiants_incorrects"
    return render_template("login.html", error=error, page="login")

@app.route("/register", methods=["GET","POST"])
def register():
    error = None
    if request.method == "POST":
        username = request.form.get("username","").strip()
        email    = request.form.get("email","").strip().lower()
        password = request.form.get("password","")
        confirm  = request.form.get("confirm","")
        if not username or len(username) < 2:
            error = "username_court"
        elif not valid_email(email):
            error = "email_invalide"
        elif len(password) < 6:
            error = "password_court"
        elif password != confirm:
            error = "password_diff"
        else:
            uid = create_user(username, email, generate_password_hash(password))
            if uid:
                session["user_id"]    = uid
                session["user_name"]  = username
                session["user_email"] = email
                return redirect(url_for("search"))
            error = "email_existe"
    return render_template("login.html", error=error, page="register")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/search")
def search():
    if "user_id" not in session:
        return redirect(url_for("login"))
    history = get_user_searches(session["user_id"])
    return render_template("search.html", user=session["user_name"], history=history)

@app.route("/scrape", methods=["POST"])
def scrape():
    if "user_id" not in session:
        return redirect(url_for("login"))
    url      = request.form.get("url","").strip()
    prix_min = float(request.form.get("prix_min",0) or 0)
    prix_max = float(request.form.get("prix_max",9999) or 9999)
    produits = scraper_liste(url, prix_min, prix_max)
    if produits:
        sauvegarder_csv(produits)
    save_search(session["user_id"], url, prix_min, prix_max, len(produits))
    return render_template("results.html",
        produits=produits, prix_min=prix_min, prix_max=prix_max,
        url=url, total=len(produits), user=session["user_name"])

@app.route("/download")
def download():
    if "user_id" not in session:
        return redirect(url_for("login"))
    csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultats_prix.csv")
    if os.path.isfile(csv_path):
        return send_file(csv_path, as_attachment=True)
    return "Aucune donnee. Fais d'abord une recherche.", 404

@app.route("/api/stats")
def stats():
    if "user_id" not in session:
        return jsonify({}), 401
    history = get_user_searches(session["user_id"])
    total_searches = len(history)
    total_products = sum(h['nb_results'] for h in history)
    return jsonify({
        "total_searches": total_searches,
        "total_products": total_products,
        "username": session["user_name"]
    })

if __name__ == "__main__":
    print("\n  ╔══════════════════════════════════╗")
    print("  ║   ShopTracker → http://127.0.0.1:5000  ║")
    print("  ╚══════════════════════════════════╝\n")
    app.run(debug=True)
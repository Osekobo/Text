# main.py
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from flask_cors import CORS
from database import db, User, Product, ContactMessage

app = Flask(__name__)
app.secret_key = "super-secret-key"  # change this in production
CORS(app)

# Database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///kione.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

# Create tables and default admin
with app.app_context():
    db.create_all()

    # Create default admin user if missing
    if not User.query.filter_by(username="admin").first():
        admin = User(username="admin")
        admin.set_password("admin123")
        db.session.add(admin)
        db.session.commit()


# ---------------------------
# HOME ROUTE (YOUR FULL HTML)
# ----------------------------
@app.route("/")
def home():
    return render_template("index.html")


# ---------------------------
# LOGIN ROUTES
# ----------------------------
@app.route("/login", methods=["GET"])
def login_page():
    return render_template("login.html")  # create template/login.html


@app.route("/login", methods=["POST"])
def login_action():
    username = request.form.get("username")
    password = request.form.get("password")

    user = User.query.filter_by(username=username).first()

    if user and user.check_password(password):
        session["user"] = user.username
        return redirect(url_for("products"))

    return render_template("login.html", error="Invalid credentials")


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login_page"))


# ---------------------------
# PRODUCTS ROUTE
# ----------------------------
@app.route("/products")
def products():
    if "user" not in session:
        return redirect(url_for("login_page"))

    all_products = Product.query.all()
    return render_template("products.html", products=all_products)


# ---------------------------
# CONTACT FORM ENDPOINT
# ----------------------------
@app.route("/contact", methods=["POST"])
def contact():
    data = request.get_json()

    new_msg = ContactMessage(
        name=data.get("name"),
        email=data.get("email"),
        subject=data.get("subject"),
        message=data.get("message")
    )
    db.session.add(new_msg)
    db.session.commit()

    return jsonify({"message": "Message received successfully!"}), 201


# ---------------------------
# RUN APP
# ----------------------------
if __name__ == "__main__":
    app.run(debug=True)

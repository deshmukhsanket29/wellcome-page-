from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy

from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    decode_token
)

# ✅ Flask App
app = Flask(__name__)

# ✅ Session Secret Key
app.secret_key = "supersecretkey"

# ✅ Database Config
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"

# ✅ JWT Secret Key (Tumhara Token)
app.config["JWT_SECRET_KEY"] = "918328c8448c410ef025089c9c1c2e75"

# ✅ Initialize DB + JWT
db = SQLAlchemy(app)
jwt = JWTManager(app)

# ---------------------------------------------------
# ✅ User Table
# ---------------------------------------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(200), unique=True, nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False)
    mobile = db.Column(db.String(20), unique=True, nullable=False)

    password = db.Column(db.String(200), nullable=False)

# ✅ Create Table
with app.app_context():
    db.create_all()

# ---------------------------------------------------
# ✅ HOME ROUTE
# ---------------------------------------------------
@app.route("/")
def home():
    return redirect("/signup")

# ---------------------------------------------------
# ✅ SIGNUP PAGE
# ---------------------------------------------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        mobile = request.form["mobile"]
        password = request.form["password"]
        confirm = request.form["confirm"]

        # ✅ Password Match
        if password != confirm:
            return "Password Not Matched ❌"

        # ✅ Duplicate Check
        if User.query.filter_by(username=username).first():
            return "User already exists ❌ Please Login"

        # ✅ Save User
        new_user = User(
            username=username,
            email=email,
            mobile=mobile,
            password=password
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect("/login")

    return render_template("signup.html")

# ---------------------------------------------------
# ✅ LOGIN PAGE
# ---------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(username=username, password=password).first()

        if user:
            # ✅ Create JWT Token
            token = create_access_token(identity=username)

            # ✅ Store Token
            session["jwt_token"] = token

            return redirect("/welcome")

        return "Invalid Username or Password ❌"

    return render_template("login.html")

# ---------------------------------------------------
# ✅ WELCOME PAGE (JWT Protected)
# ---------------------------------------------------
@app.route("/welcome")
def welcome():
    token = session.get("jwt_token")

    if not token:
        return redirect("/login")

    # ✅ Decode Token
    decoded = decode_token(token)
    username = decoded["sub"]

    return render_template("welcome.html", user=username)

# ---------------------------------------------------
# ✅ LOGOUT
# ---------------------------------------------------
@app.route("/logout")
def logout():
    session.pop("jwt_token", None)
    return redirect("/login")

# ---------------------------------------------------
# ✅ RUN APP
# ---------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)

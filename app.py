
import os
import uuid

from flask import Flask, request, redirect, url_for, flash, render_template_string
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config["SECRET_KEY"] = "my_secret_key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = os.path.join(app.root_path, "static", "uploads")

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

db = SQLAlchemy(app)

login_manager = LoginManager(app)
login_manager.init_app(app)
login_manager.login_view = "login"

# =========================
# COQUETTE PINK STYLE
# =========================

STYLE = """
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@500;600;700&family=Poppins:wght@300;400;500;600&display=swap');

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    min-height: 100vh;
    font-family: 'Poppins', sans-serif;
    color: #75495b;
    background: linear-gradient(135deg, #fff6fa, #fce4ec, #fff0f5);
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 30px;
}

.card {
    background: rgba(255, 255, 255, 0.94);
    width: 100%;
    max-width: 450px;
    padding: 40px;
    border-radius: 28px;
    border: 2px solid #f8d5e3;
    box-shadow: 0 15px 45px rgba(204, 120, 160, 0.15);
    text-align: center;
    position: relative;
}

.card::before {
    content: "୨୧";
    position: absolute;
    top: 15px;
    right: 20px;
    font-size: 25px;
    color: #e8a4c2;
}

h1, h2 {
    font-family: 'Playfair Display', serif;
    color: #b45f85;
}

h1 {
    font-size: 32px;
}

.subtitle {
    color: #bd8a9f;
    font-size: 13px;
    margin-bottom: 25px;
}

input {
    width: 100%;
    padding: 14px;
    margin: 10px 0;
    border: 1px solid #f1c6d8;
    border-radius: 15px;
    background: #fff8fb;
    font-family: 'Poppins', sans-serif;
    color: #75495b;
    outline: none;
}

input:focus {
    border-color: #d98caf;
    box-shadow: 0 0 8px #f6d4e4;
}

input[type="file"] {
    font-size: 12px;
}

button, .btn {
    display: inline-block;
    width: 100%;
    padding: 14px;
    border: none;
    border-radius: 20px;
    background: linear-gradient(135deg, #e9a9c5, #d982aa);
    color: white;
    font-weight: 600;
    font-family: 'Poppins', sans-serif;
    text-decoration: none;
    cursor: pointer;
    margin-top: 15px;
    transition: 0.2s;
}

button:hover, .btn:hover {
    transform: translateY(-2px);
    background: #c96f99;
}

a {
    color: #c06f94;
    text-decoration: none;
    font-size: 13px;
}

a:hover {
    color: #a44d78;
}

.links {
    margin-top: 25px;
}

.profile-img {
    width: 140px;
    height: 140px;
    border-radius: 50%;
    object-fit: cover;
    border: 5px solid #f4c9dc;
    padding: 4px;
    background: #fff4f9;
    box-shadow: 0 5px 20px #f3d5e3;
}

.avatar-placeholder {
    width: 140px;
    height: 140px;
    border-radius: 50%;
    background: #fbe3ed;
    display: flex;
    justify-content: center;
    align-items: center;
    font-size: 50px;
    margin: 20px auto;
    border: 4px solid #f3c5d9;
}

.flash {
    background: #fff0f6;
    border: 1px solid #f1c3d7;
    padding: 12px;
    border-radius: 15px;
    font-size: 13px;
    margin-bottom: 15px;
}

label {
    display: block;
    text-align: left;
    font-size: 13px;
    color: #a76a86;
    margin-top: 10px;
}

"""

# =========================
# USER MODEL
# =========================

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    display_name = db.Column(db.String(100), nullable=True)
    image_filename = db.Column(db.String(255), nullable=True)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png"}


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# =========================
# REGISTER
# =========================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Please fill in all fields!")
            return redirect(url_for("register"))

        if User.query.filter_by(username=username).first():
            flash("Username already exists!")
            return redirect(url_for("register"))

        new_user = User(
            username=username,
            password=generate_password_hash(password)
        )

        db.session.add(new_user)
        db.session.commit()

        flash("Account created successfully! ♡")
        return redirect(url_for("login"))

    return render_template_string("""
    <html>
    <head>
        <title>Join Us 🎀</title>
        <style>{{ style|safe }}</style>
    </head>
    <body>
        <div class="card">
            <h1>♡ Create Account ♡</h1>
            <p class="subtitle">A little pink world just for you</p>

            {% for message in get_flashed_messages() %}
                <div class="flash">{{ message }}</div>
            {% endfor %}

            <form method="POST">
                <input type="text" name="username"
                       placeholder="♡ Username" required>

                <input type="password" name="password"
                       placeholder="♡ Password" required>

                <button type="submit">Create My Account 🎀</button>
            </form>

            <div class="links">
                Already have an account?
                <a href="{{ url_for('login') }}">Login ♡</a>
            </div>
        </div>
    </body>
    </html>
    """, style=STYLE)


# =========================
# LOGIN
# =========================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            flash("Welcome back, lovely! ♡")
            return redirect(url_for("dashboard"))

        flash("Oops! Invalid username or password.")

    return render_template_string("""
    <html>
    <head>
        <title>Login 🎀</title>
        <style>{{ style|safe }}</style>
    </head>
    <body>
        <div class="card">
            <h1>♡ Welcome Back ♡</h1>
            <p class="subtitle">Your pretty little corner of the internet</p>

            {% for message in get_flashed_messages() %}
                <div class="flash">{{ message }}</div>
            {% endfor %}

            <form method="POST">
                <input type="text" name="username"
                       placeholder="♡ Username" required>

                <input type="password" name="password"
                       placeholder="♡ Password" required>

                <button type="submit">Login 🎀</button>
            </form>

            <div class="links">
                New here?
                <a href="{{ url_for('register') }}">Create an account ♡</a>
            </div>
        </div>
    </body>
    </html>
    """, style=STYLE)


# =========================
# DASHBOARD
# =========================

@app.route("/dashboard")
@login_required
def dashboard():

    user = db.session.get(User, current_user.id)

    return render_template_string("""
    <html>
    <head>
        <title>My Dashboard 🎀</title>
        <style>{{ style|safe }}</style>
    </head>
    <body>
        <div class="card">
            <h1>My Little Dashboard ♡</h1>
            <p class="subtitle">Welcome to your pink paradise</p>

            {% for message in get_flashed_messages() %}
                <div class="flash">{{ message }}</div>
            {% endfor %}

            {% if user.image_filename %}
                <img class="profile-img"
                     src="{{ url_for('static', filename='uploads/' + user.image_filename) }}"
                     alt="Profile Picture">
            {% else %}
                <div class="avatar-placeholder">🎀</div>
            {% endif %}

            <h2>{{ user.display_name or user.username }}</h2>
            <p class="subtitle">@{{ user.username }}</p>

            <a class="btn" href="{{ url_for('profile') }}">
                Edit My Profile ♡
            </a>

            <div class="links">
                <a href="{{ url_for('logout') }}">Logout ♡</a>
            </div>
        </div>
    </body>
    </html>
    """, style=STYLE, user=user)


# =========================
# PROFILE MANAGEMENT
# =========================

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():

    user = db.session.get(User, current_user.id)

    if request.method == "POST":

        display_name = request.form.get("display_name", "").strip()
        file = request.files.get("profile_picture")

        if not display_name:
            flash("Please enter a display name!")
            return redirect(url_for("profile"))

        if file and file.filename:

            if not allowed_file(file.filename):
                flash("Only JPG, JPEG, and PNG are allowed!")
                return redirect(url_for("profile"))

            if file.mimetype not in ALLOWED_MIME_TYPES:
                flash("Invalid image type!")
                return redirect(url_for("profile"))

            original_filename = secure_filename(file.filename)
            filename = str(uuid.uuid4()) + "_" + original_filename

            filepath = os.path.join(
                app.config["UPLOAD_FOLDER"], filename
            )

            file.save(filepath)

            user.image_filename = filename

        user.display_name = display_name

        db.session.commit()

        flash("Your profile is pretty now! Updated successfully ♡")
        return redirect(url_for("dashboard"))

    return render_template_string("""
    <html>
    <head>
        <title>Edit Profile 🎀</title>
        <style>{{ style|safe }}</style>
    </head>
    <body>
        <div class="card">
            <h1>Edit My Profile ♡</h1>
            <p class="subtitle">Make it as cute as you are</p>

            {% for message in get_flashed_messages() %}
                <div class="flash">{{ message }}</div>
            {% endfor %}

            {% if user.image_filename %}
                <img class="profile-img"
                     src="{{ url_for('static', filename='uploads/' + user.image_filename) }}"
                     alt="Profile Picture">
            {% else %}
                <div class="avatar-placeholder">🎀</div>
            {% endif %}

            <form method="POST" enctype="multipart/form-data">

                <label>♡ Display Name</label>
                <input type="text" name="display_name"
                       value="{{ user.display_name or '' }}" required>

                <label>♡ Profile Picture</label>
                <input type="file" name="profile_picture"
                       accept=".jpg,.jpeg,.png">

                <button type="submit">Save My Profile 🎀</button>
            </form>

            <div class="links">
                <a href="{{ url_for('dashboard') }}">Back to Dashboard ♡</a>
            </div>
        </div>
    </body>
    </html>
    """, style=STYLE, user=user)


# =========================
# LOGOUT
# =========================

@app.route("/logout")
@login_required
def logout():

    logout_user()
    flash("See you again soon! ♡")

    return redirect(url_for("login"))


# =========================
# CREATE DATABASE
# =========================

with app.app_context():
    db.create_all()


# =========================
# RUN APP
# =========================

if __name__ == "__main__":
    app.run(debug=True)

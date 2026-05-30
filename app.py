from flask import Flask, render_template_string, request, redirect, session
from flask_bcrypt import Bcrypt
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

bcrypt = Bcrypt(app)

conn = sqlite3.connect("users.db", check_same_thread=False)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS users(
id INTEGER PRIMARY KEY AUTOINCREMENT,
username TEXT UNIQUE,
password TEXT
)
""")
conn.commit()

HTML = """
<h2>Secure Login System</h2>

{% if message %}
<p>{{message}}</p>
{% endif %}

<h3>Register</h3>
<form method="POST" action="/register">
<input type="text" name="username" placeholder="Username" required><br><br>
<input type="password" name="password" placeholder="Password" required><br><br>
<button type="submit">Register</button>
</form>

<hr>

<h3>Login</h3>
<form method="POST" action="/login">
<input type="text" name="username" placeholder="Username" required><br><br>
<input type="password" name="password" placeholder="Password" required><br><br>
<button type="submit">Login</button>
</form>

{% if session.get('user') %}
<hr>
<h3>Welcome {{session['user']}}</h3>
<a href="/logout">Logout</a>
{% endif %}
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/register", methods=["POST"])
def register():
    username = request.form["username"]
    password = request.form["password"]

    hashed = bcrypt.generate_password_hash(password).decode("utf-8")

    try:
        cur.execute(
            "INSERT INTO users(username,password) VALUES(?,?)",
            (username, hashed)
        )
        conn.commit()
        return render_template_string(HTML, message="Registration Successful")
    except:
        return render_template_string(HTML, message="Username Already Exists")

@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]

    cur.execute(
        "SELECT password FROM users WHERE username=?",
        (username,)
    )
    user = cur.fetchone()

    if user and bcrypt.check_password_hash(user[0], password):
        session["user"] = username
        return redirect("/")
    else:
        return render_template_string(HTML, message="Invalid Login")

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
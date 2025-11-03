"""
vuln_app.py
Deliberately insecure Flask web app for educational use.

Vulnerabilities included (intentional):
  1) SQL Injection (login & register)
  2) Stored/Reflected XSS (message board)
  3) Command Injection (admin-run)
  4) Insecure File Handling (upload + serve)
  5) Insecure Authentication / Session management (plaintext passwords, weak secret)
  6) Race condition (file-based counter updated by two routes without locking)

Run:
  pip install flask
  python vuln_app.py
Visit: http://127.0.0.1:5000/

DO NOT DEPLOY PUBLICLY.
"""

import os
import sqlite3
import time
import threading
from flask import Flask, request, redirect, url_for, session, g, render_template_string, send_from_directory

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, 'app.db')
UPLOAD_FOLDER = os.path.join(APP_DIR, 'uploads')
COUNTER_FILE = os.path.join(APP_DIR, 'counter.txt')

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
if not os.path.exists(COUNTER_FILE):
    with open(COUNTER_FILE, 'w') as f:
        f.write('0')

app = Flask(__name__)
# INSECURE: development secret stored in code (weak)
app.secret_key = 'insecure_dev_secret_change_me'

# --- Database helpers ---
def init_db():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute('''
      CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
      );
    ''')
    cur.execute('''
      CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        comment TEXT
      );
    ''')
    try:
        cur.execute("INSERT INTO users (username, password) VALUES ('alice', 'password123');")
    except:
        pass
    con.commit()
    con.close()

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB_PATH)
    return g.db

@app.teardown_appcontext
def close_db(error):
    db = g.pop('db', None)
    if db is not None:
        db.close()

# ---------- Routes ----------
@app.route('/')
def index():
    user = session.get('username')
    html = """
    <h1>Vulnerable Demo App</h1>
    {% if user %}
      <p>Logged in as: {{user}}</p>
      <ul>
        <li><a href="/logout">Logout</a></li>
        <li><a href="/comment">Post comment</a></li>
        <li><a href="/messages">View messages</a></li>
        <li><a href="/upload">Upload file</a></li>
        <li><a href="/run">Admin command runner</a></li>
        <li><a href="/counter">Counter (race condition demo)</a></li>
      </ul>
    {% else %}
      <p><a href="/login">Login</a> | <a href="/register">Register</a></p>
    {% endif %}
    """
    return render_template_string(html, user=user)

# ---------------- Insecure Auth / SQL Injection ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        u = request.form.get('username', '')
        p = request.form.get('password', '')
        con = get_db()
        cur = con.cursor()
        # VULN: SQL injection via direct formatting; storing plaintext passwords (insecure)
        try:
            cur.execute("INSERT INTO users (username, password) VALUES ('%s', '%s');" % (u, p))
            con.commit()
            return "Registered. <a href='/login'>Login</a>"
        except Exception as e:
            return "Error registering: " + str(e)
    return """
    <h2>Register</h2>
    <form method="post">
      Username: <input name="username"><br>
      Password: <input name="password" type="password"><br>
      <input type="submit">
    </form>
    """

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        u = request.form.get('username', '')
        p = request.form.get('password', '')
        con = get_db()
        cur = con.cursor()
        # VULN: SQL injection - unsafe construction
        query = "SELECT * FROM users WHERE username = '%s' AND password = '%s';" % (u, p)
        try:
            cur.execute(query)
            row = cur.fetchone()
        except Exception as e:
            return "Database error: " + str(e)
        if row:
            # INSECURE: weak session handling, no regeneration on login
            session['username'] = u
            return redirect(url_for('index'))
        else:
            return "Login failed"
    return """
    <h2>Login</h2>
    <form method="post">
      Username: <input name="username"><br>
      Password: <input name="password" type="password"><br>
      <input type="submit">
    </form>
    """

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('index'))

# ---------------- Stored XSS (messages) ----------------
@app.route('/comment', methods=['GET', 'POST'])
def comment():
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        comment = request.form.get('comment', '')
        con = get_db()
        cur = con.cursor()
        # VULN: storing user comment without sanitization (stored XSS)
        cur.execute("INSERT INTO messages (user, comment) VALUES ('%s', '%s');" % (session['username'], comment))
        con.commit()
        return redirect(url_for('messages'))
    return """
    <h2>Post Comment</h2>
    <form method="post">
      Comment: <input name="comment"><br>
      <input type="submit">
    </form>
    """

@app.route('/messages')
def messages():
    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT user, comment FROM messages ORDER BY id DESC LIMIT 50;")
    rows = cur.fetchall()
    # VULN: reflected HTML insertion w/o escaping
    html = "<h2>Messages</h2><ul>"
    for user, comment in rows:
        html += "<li><strong>%s</strong>: %s</li>" % (user, comment)
    html += "</ul><p><a href='/'>Back</a></p>"
    return html

# ---------------- Insecure File Upload / Serving ----------------
@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        f = request.files.get('file')
        if not f:
            return "No file uploaded"
        # PARTIAL mitigation: use werkzeug secure_filename, but still insecure for demo:
        from werkzeug.utils import secure_filename
        filename = secure_filename(f.filename)
        target = os.path.join(UPLOAD_FOLDER, filename)
        # VULN: saving arbitrary uploaded content directly; no content-type or extension restriction
        f.save(target)
        return "Saved as %s. <a href='/uploads/%s'>Download</a>" % (filename, filename)
    return """
    <h2>Upload File</h2>
    <form method="post" enctype="multipart/form-data">
      File: <input type="file" name="file"><br>
      <input type="submit">
    </form>
    """

@app.route('/uploads/<path:fname>')
def uploaded_file(fname):
    # VULN: serving uploaded files directly from uploads folder
    return send_from_directory(UPLOAD_FOLDER, fname, as_attachment=False)

# ---------------- Command injection demo (dangerous) ----------------
@app.route('/run', methods=['GET', 'POST'])
def run_cmd():
    # INTENTIONALLY accessible to any logged-in user (insecure)
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        cmd = request.form.get('cmd', '')
        # VULN: passing user input directly to os.system (shell execution)
        import os
        res = os.system(cmd)
        return "<p>Command executed with return code: %s</p><p><a href='/'>Back</a></p>" % res
    return """
    <h2>Admin command runner (DEMO)</h2>
    <form method="post">
      Command: <input name="cmd" value="echo hello"><br>
      <input type="submit">
    </form>
    <p>Note: this demonstrates command injection risk.</p>
    """

# ---------------- Race condition (file-based counter) ----------------
# Two routes increment the same counter file without locking to demonstrate race condition
def read_counter():
    with open(COUNTER_FILE, 'r') as f:
        return int(f.read().strip())

def write_counter(val):
    with open(COUNTER_FILE, 'w') as f:
        f.write(str(val))

@app.route('/counter')
def counter():
    # Simple view showing current counter and links to increment (no locking)
    val = read_counter()
    html = "<h2>Counter value: %d</h2>" % val
    html += "<p><a href='/incr1'>Increment (method 1)</a> | <a href='/incr2'>Increment (method 2)</a></p>"
    html += "<p>Open two browser windows and click both increment links quickly to observe race conditions.</p>"
    html += "<p><a href='/'>Back</a></p>"
    return html

@app.route('/incr1')
def incr1():
    # VULN: read-modify-write without locking
    v = read_counter()
    # Simulate some processing time
    time.sleep(0.2)
    v += 1
    write_counter(v)
    return redirect(url_for('counter'))

@app.route('/incr2')
def incr2():
    # Another increment function that races with the above
    v = read_counter()
    # Simulate different processing time
    time.sleep(0.1)
    v += 1
    write_counter(v)
    return redirect(url_for('counter'))

# --- Initialize and run ---
if __name__ == '__main__':
    init_db()
    app.run(host='127.0.0.1', port=5000, debug=True)

"""
vuln_app.py
A deliberately insecure Flask web application for educational use.

Vulnerabilities included (intentionally):
  1) SQL Injection - unsafe string formatting used in SQL queries
  2) Reflected XSS - user-supplied comment is echoed without escaping
  3) Command Injection - user input passed directly to os.system
  4) Insecure File Handling / Auth - file uploads saved without validation; passwords stored plaintext

IMPORTANT: Run this only locally or in an isolated lab.
"""

from flask import Flask, request, redirect, url_for, session, g, render_template_string, send_from_directory
import sqlite3
import os
from werkzeug.utils import secure_filename

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, 'app.db')
UPLOAD_FOLDER = os.path.join(APP_DIR, 'uploads')
ALLOWED_EXT = set(['txt', 'png', 'jpg', 'jpeg', 'gif'])  # NOT enforced in vuln routes

app = Flask(__name__)
app.secret_key = 'dev_secret_key_for_demo'  # insecure default secret

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# --- Database helpers ---
def init_db():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute('''
      CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT  -- stored in plaintext on purpose (insecure)
      );
    ''')
    cur.execute('''
      CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        comment TEXT
      );
    ''')
    # Add a demo user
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

# --- Routes ---

@app.route('/')
def index():
    logged_in = session.get('username')
    html = """
    <h1>Insecure Demo App</h1>
    {% if logged_in %}
      <p>Logged in as: {{username}}</p>
      <p><a href="/logout">Logout</a></p>
      <p><a href="/comment">Post comment</a></p>
      <p><a href="/messages">View messages</a></p>
      <p><a href="/run">Run server command (dangerous)</a></p>
      <p><a href="/upload">Upload file</a></p>
    {% else %}
      <p><a href="/login">Login</a> | <a href="/register">Register</a></p>
    {% endif %}
    """
    return render_template_string(html, logged_in=bool(logged_in), username=logged_in)

# -------- Insecure Authentication (plaintext passwords, no rate limit) ----------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        u = request.form.get('username', '')
        p = request.form.get('password', '')
        con = get_db()
        cur = con.cursor()
        # vulnerable: storing plaintext, no validation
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
        # VULNERABLE: SQL injection via direct string formatting
        query = "SELECT * FROM users WHERE username = '%s' AND password = '%s';" % (u, p)
        cur.execute(query)
        row = cur.fetchone()
        if row:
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

# --------- Reflected XSS in messages (user-supplied comment echoed) ----------
@app.route('/comment', methods=['GET', 'POST'])
def comment():
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        comment = request.form.get('comment', '')
        con = get_db()
        cur = con.cursor()
        # VULNERABLE: storing comments without sanitization or escaping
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
    cur.execute("SELECT user, comment FROM messages ORDER BY id DESC LIMIT 20;")
    rows = cur.fetchall()
    # VULNERABLE: reflected XSS - comments are inserted into HTML with no escaping
    html = "<h2>Messages</h2><ul>"
    for user, comment in rows:
        html += "<li><strong>%s</strong>: %s</li>" % (user, comment)
    html += "</ul><p><a href='/'>Back</a></p>"
    return html

# --------- Command injection demo (dangerous: do not expose) ----------
@app.route('/run', methods=['GET', 'POST'])
def run_cmd():
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        cmd = request.form.get('cmd', '')
        # VULNERABLE: passing user input directly to os.system
        # (Intended vulnerability: command injection)
        res = os.system(cmd)
        return "<p>Command executed with return code: %s</p><p><a href='/'>Back</a></p>" % res
    return """
    <h2>Run Server Command (DANGEROUS)</h2>
    <form method="post">
      Command: <input name="cmd" value="echo hello"><br>
      <input type="submit">
    </form>
    <p>Note: This route demonstrates command injection vulnerability.</p>
    """

# --------- Insecure file upload (no extension checks / no path sanitization) ----------
@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        f = request.files.get('file')
        if not f:
            return "No file"
        # VULNERABLE: filename is accepted and saved without strict validation
        # using werkzeug secure_filename but we still allow any content & do not restrict type
        filename = secure_filename(f.filename)
        target = os.path.join(UPLOAD_FOLDER, filename)
        f.save(target)  # saving user-provided file directly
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
    # Insecure: serving uploaded files directly; allows user to upload and then access any content
    return send_from_directory(UPLOAD_FOLDER, fname, as_attachment=False)

# --- Initialize DB and run ---
if __name__ == '__main__':
    init_db()
    app.run(host='127.0.0.1', port=5000, debug=True)

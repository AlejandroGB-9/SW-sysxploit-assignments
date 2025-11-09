# app.py
import os
import sqlite3
import re 
import hashlib
from datetime import datetime
from flask import Flask, request, redirect, url_for, session, g, render_template_string, send_from_directory

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, 'app.db')
UPLOAD_FOLDER = os.path.join(APP_DIR, 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
# INSECURE: development secret in code (intentional for this lab)
app.secret_key = 'uSoc1a4l_Password'

# --- Base HTML (no logo) ---
BASE_HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{{ title or "uSocial" }}</title>
  <link rel="stylesheet" href="/static/style.css">
</head>
<body>
  <header class="site-header">
    <div class="wrap">
      <div class="brand">
        <div class="brand-text">
          <div class="title">&#x1F5FC; uSocial</div>
          <div class="subtitle">A social app under development</div>
        </div>
      </div>

      {% if session.get('username') %}
        <nav class="top-nav">
          <a href="/">Home</a>
          <a href="/messages">Messages</a>
          <a href="/comment">Comments</a>
          <a href="/upload">Uploads</a>
          <a href="/run">Admin</a>
        </nav>
        <div class="user-area">
          <div class="badge">Signed in as <strong>{{ session.get('username') }}</strong></div>
          <a class="btn ghost" href="/logout">Sign out</a>
        </div>
      {% else %}
        <nav class="top-nav">
          <a href="/login">Sign In</a>
          <a href="/register">Register</a>
        </nav>
      {% endif %}
    </div>
  </header>

  <div class="page wrap">
    <main class="content">
      <div class="card">
        {{ content|safe }}
      </div>
    </main>
  </div>

  <footer class="site-footer">
    <div class="wrap">
      <span>uSocial — a social app for people</span>
    </div>
  </footer>
</body>
</html>
"""

def render_page(content, title=None):
    return render_template_string(BASE_HTML, content=content, title=title)

# --- DB helpers ---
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
        cur.execute("INSERT INTO users (username, password) VALUES ('admin', 'admin');")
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
    # Protected: requires login
    if 'username' not in session:
        return redirect(url_for('login'))

    html = """
    <h1>Welcome to uSocial &#x1F44B;!</h1>
    <div class="grid">
      <div class="tile">
        <h3>Getting started</h3>
        <p>In this new app you can comment, explore messages, upload files for others to see and use.</p>
      </div>
      <div class="tile">
        <h3>Quick links</h3>
        <ul>
          <a href="/messages">&#x1F48C; Messages</a><br><br>
          <a href="/comment">&#x1F4BB; Comment</a><br><br>
          <a href="/upload">&#x1F4BE; Upload file</a><br>
        </ul>
      </div>
    </div>
    """
    return render_page(html, title="Home - uSocial")


def validate_text(u):
    if not u:
        return False, "El nombre de usuario no puede estar vacío."
    if len(u) < 3 or len(u) > 30:
        return False, "El nombre de usuario debe tener entre 3 y 30 caracteres."
    if not re.match(r"^[A-Za-z0-9_.\-=' ]+$", u):
        return False, "Nombre de usuario inválido. Solo se permiten letras, números, '_' , '-' y '.'."
    if u.lower() == 'admin':
        return False, "El nombre de usuario 'admin' está reservado y no se puede registrar."
    return True, ""

def setCookie(hash:str):
    return f"""
              <script>
              var cookieValue = "{hash}";
              localStorage.setItem('sessionId', cookieValue);
              </script>
              """

# ---------------- Insecure Auth / SQL Injection ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    # If logged in, don't show register (separate flows)
    if 'username' in session:
        return redirect(url_for('index')) 
    if request.method == 'POST':
        u = request.form.get('username', '')
        p = request.form.get('password', '')
        con = get_db()
        cur = con.cursor()
        # VULN: SQL injection via direct formatting; storing plaintext passwords (intentional)
        try:
            if not validate_text(u) or not validate_text(p):
              raise Exception("Invalidate string")
            cur.execute("INSERT INTO users (username, password) VALUES ('%s', '%s');" % (u, p))
            con.commit()
            hash_object = hashlib.sha256(app.secret_key.encode())  # encode() converts string to bytes
            hex_dig = hash_object.hexdigest()  # Get the hexadecimal representation
            return render_page(setCookie(hex_dig) + "<h2>Registered</h2><p>Account created. <a href='/login'>Login</a></p>", title="Registered")
        except Exception as e:
            return render_page("<h2>Error registering</h2><p class='alert alert-danger'>%s</p>" % str(e), title="Error")
    html = """
    <h2>Register</h2>
    <form method="post" class="form">
      <label>Username</label><input name="username" required>
      <label>Password</label><input name="password" type="password" required>
      <div><input type="submit" value="Create account" class="btn"></div>
    </form>
    """
    return render_page(html, title="Register")


@app.route('/login', methods=['GET', 'POST'])
def login():
    # If already logged in, redirect to home
    if 'username' in session:
        return redirect(url_for('index'))

    if request.method == 'POST':
        u = request.form.get('username', '')
        p = request.form.get('password', '')
        con = get_db()
        cur = con.cursor()
        # VULN: SQL injection - unsafe construction (intentional)
        query = "SELECT * FROM users WHERE username = '%s' AND password = '%s';" % (u, p)
        try:
            if not validate_text(u) or not validate_text(p):
              raise Exception("Invalidate string")
            cur.execute(query)
            row = cur.fetchone()
        except Exception as e:
            return render_page("<h2>DB error</h2><p class='muted'>%s</p>" % str(e), title="DB Error")
        if row:
            # INSECURE: weak session handling, no session regeneration
            session['username'] = u
            return redirect(url_for('index'))
        else:
            return render_page("<h2>Login failed</h2><p class='alert alert-danger'>Invalid credentials</p>", title="Login Failed")

    html = """
    <h2>Sign in</h2>
    <form method="post" class="form">
      <label>Username</label><input name="username" required>
      <label>Password</label><input name="password" type="password" required>
      <div><input type="submit" value="Sign in" class="btn"></div>
    </form>
    """
    return render_page(html, title="Sign in")


@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))


# ---------------- Stored XSS (messages / comment) ----------------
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
    html = """
    <h2>&#x1F4BB; New Comment</h2>
    <form method="post" class="form">
      <label>Comment</label>
      <textarea name="comment" rows="4" placeholder="What are you thinking about..."></textarea>
      <div><input type="submit" value="Post" class="btn"></div>
    </form>
    """
    return render_page(html, title="New Comment")


@app.route('/messages')
def messages():
    if 'username' not in session:
        return redirect(url_for('login'))
    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT user, comment FROM messages ORDER BY id DESC LIMIT 50;")
    rows = cur.fetchall()
    # VULN: rendering message content without escaping (intentional)
    html = "<h2>&#x1F48C; Messages</h2><ul class='messages'>"
    for user, comment in rows:
        html += "<li><div class='meta'><strong>%s</strong></div><div class='msg'>%s</div></li>" % (user, comment)
    html += "</ul>"
    return render_page(html, title="Messages")

# ---------------- Insecure File Upload / Serving ----------------
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx'}  # allowed last extensions

def allowed_file(filename):
    # Get the last extension after the final dot
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()  # only the last extension
    return ext in ALLOWED_EXTENSIONS


# ---------------- Insecure File Upload / Serving ----------------
@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        f = request.files.get('file')
        if not f:
            return render_page("<h2>No file</h2><p>Please choose a file</p>", title="Upload")
        
        if not allowed_file(filename):
            return render_page("<h2>Invalid file type</h2><p>Only allowed document/image types.</p>", title="Upload")
        
        from werkzeug.utils import secure_filename
        filename = secure_filename(f.filename)
        target = os.path.join(UPLOAD_FOLDER, filename)
        # VULN: saving arbitrary uploaded content directly; no content-type or extension restriction
        f.save(target)
        html = "<h2>Uploaded</h2><p>Saved as <code>%s</code>. <a href='/uploads/%s'>View</a></p>" % (filename, filename)
        return render_page(html, title="Uploaded")
    html = """
    <h2>&#x1F4BE; Upload file</h2>
    <form method="post" enctype="multipart/form-data" class="form">
      <input type="file" name="file" required>
      <div><input type="submit" value="Upload" class="btn"></div>
    </form>
    """
    return render_page(html, title="Upload")


@app.route('/uploads/<path:fname>')
def uploaded_file(fname):
    if not allowed_file(fname):
      return render_page("<h2>Invalid file type</h2><p>Only allowed document/image types.</p>", title="Upload")
    # VULN: serving uploaded files directly from uploads folder (intentional)
    return send_from_directory(UPLOAD_FOLDER, fname, as_attachment=False)


# ---------------- Command injection demo (dangerous) ----------------
@app.route('/run', methods=['GET', 'POST'])
def run_cmd():
    if 'username' not in session:
        return redirect(url_for('login'))
    user = session['username']

    # Page is visible to any logged-in user, but only admin can execute commands
    if user != 'admin':
        html = """
        <h2>Admin command runner</h2>
        <p class="muted">You can view this page but are not authorized to execute commands.</p>
        <form method="post" class="form">
          <label>Command (disabled)</label>
          <input name="cmd" value="echo hello" disabled class="cmd-input">
          <div><input type="submit" value="Execute" class="btn" disabled></div>
        </form>
        <p class="small">If you believe this is an error contact the repository owner.</p>
        """
        return render_page(html, title="Admin Runner")

    # admin may POST commands (INSECURE: command injection)
    if request.method == 'POST':
        cmd = request.form.get('cmd', '')
        # VULN: passing user input directly to os.system (intentional)
        res = os.system(cmd)
        html = "<h2>Command executed</h2><p class='muted'>Return code: %s</p><p><a href='/run'>Back</a></p>" % res
        return render_page(html, title="Command result")

    html = """
    <h2>Admin command runner</h2>
    <p class="muted">Only the admin can execute commands.</p>
    <form method="post" class="form">
      <label>Command</label>
      <input name="cmd" value="echo hello" class="cmd-input">
      <div><input type="submit" value="Execute" class="btn"></div>
    </form>
    """
    return render_page(html, title="Admin Runner")


# --- Initialize and run ---
if __name__ == '__main__':
    init_db()
    app.run(host='127.0.0.1', port=5000, debug=True)

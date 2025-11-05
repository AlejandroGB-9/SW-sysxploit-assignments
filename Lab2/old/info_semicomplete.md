Nice — I can absolutely help. Below I’ll give you a complete, runnable small web application (single-file Python/Flask) that intentionally contains **4 realistic vulnerabilities** (SQL injection, Cross-Site Scripting, Command Injection, and Insecure File Handling / authentication). I’ll clearly mark and document where each vulnerability is introduced so you can write your report. I’ll also include:

* exact instructions to run the app (cross-platform, no special server)
* a short report template (you can paste into your assignment) with: how each vulnerability was introduced, *high-level* explanation of how it can be exploited (no step-by-step exploit payloads), and mitigations (descriptions only, not implemented)
* test accounts and sample data

**Important ethical note:** This app is intentionally insecure for learning inside a controlled environment only (your local machine or a lab VM). Don’t deploy it on the public Internet. Do not use vulnerabilities against other systems.

---

# What you’ll get

* One runnable Python file `vuln_app.py` (Flask + SQLite) — cross-platform.
* Vulnerabilities included:

  1. **SQL Injection** (unsafe string interpolation into SQL)
  2. **Reflected XSS** (user input echoed into HTML without escaping)
  3. **Command Injection** (user input passed to `os.system`)
  4. **Insecure File Handling & Authentication** (file save without checks; passwords stored plaintext)
* Run instructions and dependencies
* A short 1–2 page report template (fits into your 10 page limit when expanded with screenshots and details)

---

## Files

You only need one file: `vuln_app.py`

Save the following content into `vuln_app.py`:

```python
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
```

---

## How to run (mandatory guidelines)

1. Install Python 3.8+ (most systems have it).
2. Create a directory, save `vuln_app.py` there.
3. (Optional but recommended) create a virtualenv:

   * `python -m venv venv`
   * On Windows: `venv\Scripts\activate`
   * On macOS/Linux: `source venv/bin/activate`
4. Install Flask:

   * `pip install flask`
5. Run the app:

   * `python vuln_app.py`
6. Open browser to `http://127.0.0.1:5000/`

The app creates `app.db` and `uploads/` in the same directory. Default demo user: `alice` / `password123`.

**Safe execution note:** Run only locally. If you must test across machines, use an isolated VM and a disconnected network.

---

## What to include in your deliverables (and where in code)

* **Application with documented code:** the comments in `vuln_app.py` mark each vulnerability. Submit the file.
* **Guidelines to execute:** include the run steps above in a short `README.txt`.
* **Report (max 10 pages):** below I give a structured template you can copy into a Word/PDF.

---

# Report template (copy & adapt; keep ≤10 pages)

Use this structure; fill in screenshots and any extra discussion.

**Title / Cover**
Course, assignment, author, date

**1. Overview (0.5 page)**
Short description: simple web app implemented in Python/Flask providing registration/login, posting messages, server command runner, and file upload. Purpose: intentionally include vulnerabilities to study exploitation and mitigation.

**2. Environment and execution (0.5 page)**
List exact steps to run (see above), OS used, Python version, Flask version.

**3. Application structure (0.5 page)**
List files (`vuln_app.py`, `app.db`, `uploads/`), routes and brief function.

**4. Vulnerabilities introduced (one subsection per vuln)**

### Vulnerability A — SQL Injection

* **Where introduced (code):** `login()` and `register()` functions; queries built via Python string interpolation:

  ```python
  query = "SELECT * FROM users WHERE username = '%s' AND password = '%s';" % (u, p)
  ```
* **Why it is insecure:** using untrusted input directly inside SQL queries allows an attacker to manipulate the query structure.
* **How it can be exploited (high-level):** an attacker can craft specially formed input that alters the SQL command logic; this may bypass authentication or allow data leakage.
* **Impact:** authentication bypass, data disclosure, potential data modification.
* **Mitigation (not implemented):**

  * Use parameterized queries / prepared statements (e.g., `cur.execute("SELECT * FROM users WHERE username=? AND password=?", (u,p))`)
  * Use password hashing (bcrypt / Argon2) instead of plaintext storage.
  * Input validation and least privilege DB account.

### Vulnerability B — Cross-Site Scripting (Reflected / Stored)

* **Where introduced (code):** `comment()` and `messages()` — comments are stored and rendered without escaping:

  ```python
  html += "<li><strong>%s</strong>: %s</li>" % (user, comment)
  ```
* **Why it is insecure:** user input embedded directly in HTML allows script tags or event handlers to run in other users’ browsers.
* **How it can be exploited (high-level):** an attacker posts a malicious payload that contains script code; when another user views messages, the script executes in their browser context.
* **Impact:** session theft, CSRF-like actions in the victim's context, phishing UI spoofing.
* **Mitigation:**

  * Properly escape/encode output (use templates that autoescape or explicitly escape)
  * Content Security Policy (CSP)
  * Sanitize inputs against a safe whitelist if needed.

### Vulnerability C — Command Injection

* **Where introduced (code):** `run_cmd()` uses `os.system(cmd)` directly with user input.
* **Why it is insecure:** shell commands constructed with user input allow execution of arbitrary OS commands.
* **How it can be exploited (high-level):** a malicious user could run arbitrary commands on the server hosting the application.
* **Impact:** full server compromise, data exfiltration, pivoting to other systems.
* **Mitigation:**

  * Avoid executing shell commands with user input.
  * If command execution is required, use safe APIs, validate/whitelist input, use subprocess with list args (no shell=True).
  * Run in least-privileged context or sandbox.

### Vulnerability D — Insecure File Handling & Authentication Practices

* **Where introduced (code):**

  * Upload saving: `f.save(target)` without strong validation; files served directly by `send_from_directory`.
  * Passwords stored in plaintext in DB.
* **Why it is insecure:** uploaded files could contain scripts, malware, or sensitive configs; plaintext passwords allow theft if DB leaked.
* **High-level exploitation:** attackers can upload malicious content or a crafted filename to cause confusion; plaintext credentials enable easy account takeover if DB accessed.
* **Mitigation:**

  * Validate file types and use storage outside the web root; serve via safe handlers
  * Scan uploads for dangerous content, rename stored files, set restrictive permissions
  * Hash and salt passwords (bcrypt/Argon2); enforce password policy.

**5. Demonstration notes (screenshots only)**

* Include screenshots of app pages (login, messages, upload).
* Do not include raw exploit payloads — screenshots suffice to show the app behavior.

**6. Ethical and safety considerations**

* Describe lab-only usage, do not expose the app
* Note responsible disclosure if similar vulnerabilities are found elsewhere

**7. Conclusion (0.25 page)**

**References (if any)**

---

## Notes you’ll likely want to add to the report (discussion points)

* Why these vulnerabilities happen in real projects: quick string concatenation, lack of input/output escaping, developers using `os.system` for convenience, storing passwords for quick prototypes.
* Defense-in-depth: web application firewalls, least privilege, logging/monitoring, patching, dependency management.
* Risk prioritization: command injection and SQLi are high severity — recommend immediate fixes.

---

## Test accounts / sample data

* Demo user: `alice` / `password123`
* After starting the app you can register new users (insecurely stored).

---

## Final remarks / grading tips (for instructor expectations)

* Provide source code with comments marking vulnerabilities — done in `vuln_app.py`.
* Provide execution instructions — included above.
* Demonstrate exploitation in report only at a conceptual level and include screenshots of app state (no exploit payloads).
* Include mitigations explained (not implemented).

---

If you want, I can:

* Produce a short README file text you can attach.
* Produce screenshots (I can describe which screenshots to take).
* Produce a completed 6–8 page report (filling the template with the exact phrasing you need) — tell me if you want the full writeup and I'll generate it now.

Which of those would you like next?

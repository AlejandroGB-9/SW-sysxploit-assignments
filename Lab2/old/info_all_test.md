B — Tests to perform (lab/test plan)

Below is a structured test plan for each vulnerability. For each test, I give the action, the expected insecure behaviour, and a mitigation check you should perform after fixing.

Reminder: run all tests locally. If you capture results/screenshots for your report, omit raw exploit payloads in any public materials unless your course permits them.

1) SQL Injection (login & register)

Objective: Show that untrusted input can alter SQL query behavior.

Setup: Start the app, open /login and /register. Demo account: alice / password123.

Test action (conceptual): Submit specially crafted input in the username or password field intended to manipulate the SQL query logic (for example, an input that closes the string and adds an always-true condition).

Expected insecure behavior: Authentication bypass or database error revealing SQL details. You may be able to login without valid credentials or observe query-related errors.

Evidence to capture: Screenshot showing you logged in as a user without correct password OR an error page containing DB error text.

Mitigation check: After applying prepared statements / parameterized queries and hashing passwords, re-run same input; the app should not authenticate and should not reveal DB errors.

2) Stored / Reflected Cross-Site Scripting (XSS)

Objective: Demonstrate that messages/comments are stored and rendered without escaping.

Setup: Login as a test user.

Test action (conceptual): Post a message that includes HTML/script content (script-like payload).

Expected insecure behavior: When viewing /messages, the HTML or script content appears unescaped and may alter page contents or run in the browser (for example UI elements change or alert dialogs).

Evidence to capture: Screenshot of the message rendering that shows HTML not escaped (do not include screenshots of executed popups if your environment/policy discourages active JS execution).

Mitigation check: After escaping output (or using templating auto-escaping), re-post and confirm the content is rendered as plain text (special characters are escaped), not executed.

3) Command Injection

Objective: Show that user-supplied command text is executed on the host.

Setup: Login and visit /run.

Test action (conceptual): Submit command-like input intended to invoke additional shell behavior (e.g., chaining commands).

Expected insecure behavior: Server executes provided input; you may see side effects (command output may appear in logs, or return code displayed).

Evidence to capture: Screenshot of the /run response showing return code or other noticeable output; server console logs showing executed commands.

Mitigation check: Replace os.system with safer subprocess APIs using list args and no shell, validate/whitelist allowed commands, or avoid running shell commands. Re-test: injection attempts should not run arbitrary OS commands.

4) Insecure File Handling / File download

Objective: Demonstrate that arbitrary uploads are accepted and served.

Setup: Login and go to /upload.

Test action: Upload different file types (e.g., text file, image, or a file named suspiciously). Observe the returned download link (/uploads/<name>).

Expected insecure behavior: Uploaded files are saved and served directly from uploads/ with no type restrictions; an attacker could upload executable/script content or attempt filename tricks.

Evidence to capture: Screenshot of upload confirmation and then of the served uploaded file in the browser.

Mitigation check: After applying validation (restrict types/extensions, store outside the web root, generate safe filenames), confirm uploads are restricted and cannot be directly executed.

5) Insecure Authentication / Session Management

Objective: Show weak password storage and session handling.

Setup: Inspect the created app.db file.

Test action: Open app.db using sqlite3 or a DB browser and view users table.

Expected insecure behavior: Passwords stored in plaintext (visible in DB). Sessions use a hard-coded secret (visible in code).

Evidence to capture: Screenshot of DB showing plaintext password; screenshot of code showing secret key in source.

Mitigation check: After applying password hashing (bcrypt/argon2) and using environment-based secret keys and regenerating session IDs on login, stored passwords should be hashed and the secret no longer hard-coded.

6) Race condition (file-based counter)

Objective: Demonstrate lost updates due to concurrent access.

Setup: Start the app and open /counter in two browser windows (or use two terminal curl commands).

Test action: Rapidly click Increment (method 1) in one window and Increment (method 2) in the other (or send two HTTP requests near-simultaneously).

Expected insecure behavior: Because both routes read, sleep, then write back, some increments will be lost — counter increases less than the number of clicks. Observed inconsistent or missing increments demonstrate the race condition.

Evidence to capture: Steps + timestamps, or a quick screen recording or sequential screenshots showing counter values before and after simultaneous clicks and the lost increment(s).

Mitigation check: After adding file locking (e.g., threading.Lock() or OS-level exclusive locks), rerun concurrent increments; counter should reliably increment for each request.

Additional test checklist (optional)

Access control checks: try to access /run, /upload, /comment when not logged in — app currently redirects to login but some resources may be reachable.

Error handling info leak: trigger malformed requests and observe whether stack traces or DB errors are shown (in debug=True mode Flask shows stack traces — note: do not leave debug enabled in production).

Directory traversal checks: attempt to fetch unexpected files from /uploads/<path> (the app uses send_from_directory so it's relatively safe for path handling, but uploaded filenames can still be crafted). Test uploading a file with a suspicious name to see how it's stored.

How to record results for your report

For each vulnerability include:

Code snippet showing the vulnerable line(s) (copy/paste).

A short description of the test you executed (steps).

Evidence: one or two screenshots (or terminal output) demonstrating the insecure behavior.

Mitigations: short bullet list of concrete fixes (parameterized queries, output escaping, no os.system, store files safely, password hashing, locks for concurrency).

Keep the overall report ≤10 pages (exclude cover page). Use appendices for large screenshots if needed.

Quick run instructions recap

Create a folder, place vuln_app.py there.

(Optional) create and activate a virtualenv.

Install Flask: pip install flask

Run: python vuln_app.py

Open http://127.0.0.1:5000/ in your browser.

Demo user exists: alice / password123.

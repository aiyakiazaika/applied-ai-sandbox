# CLAUDE.md

Context Claude Code reads automatically when started in this repo.

## What this project is

A tiny Flask web application used as the practice playground for the
**Code2College Applied AI Cohort**. It's intentionally incomplete — each
task in `tasks/` walks the student through fixing or adding one piece.

## Stack

- Python 3.10+
- Flask 3.x
- pytest
- Jinja2 templates, vanilla HTML/CSS

## How to run things

```bash
# Run the app
python app.py
# → http://localhost:5000

# Run all tests
pytest

# Run tests for a single task
pytest tests/test_task_01.py
```

## Conventions

- Each task corresponds to a `tests/test_task_NN.py` file. The task is
  "done" when those tests pass.
- Don't edit `tests/` to make them pass — change `app.py` / `templates/`
  instead.
- Keep changes scoped to the task. Don't refactor unrelated files.
- When unsure, prefer reading the test file first — it tells you exactly
  what behavior is expected.

## Working with Claude here

- Always read the task file before writing code.
- Plan before implementing — ask Claude for a plan first.
- Run `pytest` after each substantive change.
- If Claude proposes editing a test to "make it pass," push back. The
  tests are the spec.

## Step 2 - CLAUDE.md behaviors

- It tells Claude to run pytest after changes, so it doesn't ship broken code.
- It specifies the entry point app.py, so Claude doesn't waste time searching for it.
- It says never edit test files, so Claude can't cheat by making tests pass the wrong way.


## Step 3 - bad-context run
- Assumed: The templates were checked as it might have thought they would help with the task. Read the task files too. Assumed it needed to check almost every file.
- Got Wrong: I think checking confest wasn't necessary? Instead of asking me it went and checked way too many diles and then at the end asked me a question which should have been asked before for clarification. Also assumed  about design where there might have to be a trade off. Claude though protecting notes new with a login redicted would break the existing task-01 tests 
- Asked: How should login enforcement work? (Full enforcement recommended/ UI only gate)


## Step 4 - good-context run
-  Here is Claude's plan:
╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌
 Plan: Add login flow to applied-ai-sandbox

 Context

 The sandbox app currently stores notes in-memory with no concept of users. The goal is to add register/login/logout via Flask-Login + Werkzeug,
 persisting users in SQLite, so each logged-in user sees only their own notes. Anonymous visitors hitting / or /notes/new must be redirected to
 /login.

 Critical constraint: tests/test_task_01.py is currently passing and must continue to pass. Its conftest creates the app with TESTING=True and never
 authenticates — if we naively add @login_required, all task-01 tests break. The fix is a before_request guard that auto-logs in a synthetic test user
  when TESTING=True.

 tests/test_task_02.py is currently failing (the delete route is not implemented), so it is outside scope.

 ---
 New dependencies

 pip install flask-login flask-sqlalchemy

 These are not yet in the venv. Must be installed before the app runs.

 ---
 Files to change

 ┌─────────────────────────┬───────────────────────────────────────────────────────────┐
 │          File           │                          Action                           │
 ├─────────────────────────┼───────────────────────────────────────────────────────────┤
 │ models.py               │ Create – db (SQLAlchemy instance) + User model            │
 ├─────────────────────────┼───────────────────────────────────────────────────────────┤
 │ app.py                  │ Update – wire DB, login_manager, new routes, note scoping │
 ├─────────────────────────┼───────────────────────────────────────────────────────────┤
 │ templates/login.html    │ Create                                                    │
 ├─────────────────────────┼───────────────────────────────────────────────────────────┤
 │ templates/register.html │ Create                                                    │
 ├─────────────────────────┼───────────────────────────────────────────────────────────┤
 │ templates/home.html     │ Update – add logout link, show logged-in username         │
 └─────────────────────────┴───────────────────────────────────────────────────────────┘

 ---
 Step-by-step plan

 1. models.py (new file)

 from flask_sqlalchemy import SQLAlchemy
 from flask_login import UserMixin
 from werkzeug.security import generate_password_hash, check_password_hash

 db = SQLAlchemy()

 class User(UserMixin, db.Model):
     id = db.Column(db.Integer, primary_key=True)
     username = db.Column(db.String(80), unique=True, nullable=False)
     password_hash = db.Column(db.String(200), nullable=False)

     def set_password(self, password):
         self.password_hash = generate_password_hash(password)

     def check_password(self, password):
         return check_password_hash(self.password_hash, password)

 2. app.py updates

 Imports: add flask_login (LoginManager, login_user, logout_user, login_required, current_user), import db and User from models.

 create_app() additions:

 - DB URI: sqlite:///users.db normally; sqlite:///:memory: when TESTING=True
 - Call db.init_app(app) and db.create_all() inside with app.app_context()
 - Wire login_manager (login_view = "login")
 - @login_manager.user_loader returns User.query.get(user_id)

 TESTING bypass — before_request hook:
 @app.before_request
 def _auto_login_in_tests():
     if app.config.get("TESTING") and not current_user.is_authenticated:
         test_user = db.session.get(User, 1)
         if not test_user:
             test_user = User(username="__test__")
             test_user.set_password("x")
             db.session.add(test_user)
             db.session.commit()
         login_user(test_user)
 This makes every test request appear authenticated as __test__ (id=1) without any conftest changes.

 Updated routes:

 - / — add @login_required; filter: [n for n in app.notes if n.get("user_id") == current_user.id]
 - /notes/new — add @login_required; append "user_id": current_user.id to each note dict

 New routes:

 GET  /register  → render register.html
 POST /register  → validate username unique, create User, redirect to /login
 GET  /login     → render login.html
 POST /login     → check credentials, call login_user(), redirect to /
 GET  /logout    → call logout_user(), redirect to /login

 Validation:
 - Register: username required + unique; password required; passwords-match check (confirm field)
 - Login: wrong credentials → re-render with a generic "Invalid username or password" error

 3. templates/login.html (new)

 Standalone page (no base template, matching existing style). Fields: username, password. Shows error if set.

 4. templates/register.html (new)

 Standalone page. Fields: username, password, confirm. Shows error if set.

 5. templates/home.html update

 Add a small nav bar showing Logged in as {{ current_user.username }} and a Logout link (GET /logout).

 ---
 Why task-01 tests keep passing

 ┌────────────────────────────────────────────┬────────────────────────────────────────────────────────────────────────────────────────────────────┐
 │                    Test                    │                                            What happens                                            │
 ├────────────────────────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ test_empty_title_shows_error               │ before_request logs in test user → @login_required passes → route runs → 200 with error            │
 ├────────────────────────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ test_empty_body_shows_error                │ same                                                                                               │
 ├────────────────────────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ test_valid_submit_redirects_and_persists   │ route runs → appends {"title":"First","body":"…","user_id":1} to app.notes → 302;                  │
 │                                            │ any(n["title"]=="First" for n in app.notes) → True                                                 │
 ├────────────────────────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ test_invalid_submit_preserves_typed_values │ route runs → 200 with typed title preserved                                                        │
 └────────────────────────────────────────────┴────────────────────────────────────────────────────────────────────────────────────────────────────┘

 ---
 Verification

 1. pip install flask-login flask-sqlalchemy
 2. pytest tests/test_task_01.py — all 4 pass
 3. python app.py → browser:
   - / redirects anonymous to /login ✓
   - Register user A, log in, add note "A's note"
   - Log out, register user B, log in, add note "B's note"
   - Each user sees only their own note ✓
   - /logout lands on /login ✓
╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌

───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
 Claude has written up a plan and is ready to execute. Would you like to proceed?

 ❯ 1. Yes, and use auto mode
   2. Yes, manually approve edits
   3. No, refine with Ultraplan on Claude Code on the web
   4. Tell Claude what to change
      shift+tab to approve with this feedback

 ctrl-g to edit in  Notepad  · ~\.claude\plans\typed-forging-treasure.md



## Step 5 - comparison 
- Most-impactful line: The "Files to Change" was the most impactful as it has all the actions that need to happen in order to implement the correct plan prompted.
- Line Claude ignored: None visibly — it followed every constraint including the TESTING bypass requirement
- Context I wish I'd included: A clear preference for which session library to use for Flask-Login, so it didn't have to assume and upfront note that task-01 tests must stay passing so it asks about that first instead of last


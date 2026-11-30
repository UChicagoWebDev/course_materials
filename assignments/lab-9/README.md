# Lab 9: Passwords, Tests, and Deployment

**DUE: Friday, December 4 by 8:30pm**

This folder holds a working Flask app with a single-page React front end.
People can sign up and log in. It has one serious problem: it stores
passwords in **cleartext**. Anyone who gets a copy of the database (a backup,
a stolen laptop, a SQL injection bug) learns every user's password, and
probably their password for other sites too.

Today we will fix that, prove it's fixed with tests, and then put the app on
the public internet.

## Setup

From this folder, make a virtual environment and install the requirements:

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Create the database, then run the development server:

```bash
flask --app passwords init-db
flask --app passwords run --debug
```

Open http://127.0.0.1:5000, sign up a user, and log in. Then look at what
got stored:

```bash
sqlite3 instance/passwords.sqlite3 "SELECT * FROM users;"
```

There's your password, in plain sight.

### What's in here

| File | What it does |
| --- | --- |
| `passwords/__init__.py` | `create_app()` builds the Flask app and defines the routes |
| `passwords/db.py` | Opens the SQLite connection and adds the `init-db` command |
| `passwords/schema.sql` | Creates the `users` table |
| `passwords/static/` | The React front end (`index.html`, `script.js`, `style.css`) |
| `tests/conftest.py` | pytest fixtures: a fresh app and empty database for each test |
| `tests/test_app.py` | One example test. You'll write the rest |

The API:

| Request | Success | Failure |
| --- | --- | --- |
| `POST /api/signup` with `{"username", "password"}` | `201` | `409` if the username is taken |
| `POST /api/login` with `{"username", "password"}` | `200` | `401` for a wrong username or password |

## Stage 1: Hash passwords with argon2id

Change the app so that it never stores a password, only a hash of it.

- Add `argon2-cffi` to `requirements.txt` and install it.
- In `signup()`, hash the password with argon2's `PasswordHasher` and store
  the hash. Its default algorithm is argon2id, and it generates a random salt
  for every hash.
- In `login()`, use `PasswordHasher.verify()` to check the submitted
  password against the stored hash. A wrong password raises
  `argon2.exceptions.VerifyMismatchError`. Return `401`, not a `500`.
- An unknown username and a wrong password should get the same response, so
  that an attacker can't use the login form to find out who has an account.
- Run `flask --app passwords init-db` again to clear out the cleartext rows,
  sign up a user, and look at the database. You should see something like
  `$argon2id$v=19$m=65536,t=3,p=4$...`.

Answer in a comment at the top of `passwords/__init__.py`:

1. Sign up two users with the same password. Why are their stored hashes
   different?
2. What do the `m`, `t`, and `p` values in the stored hash mean? Why would
   you *want* a password hash to be slow?
3. Why is a fast hash like SHA-256 a bad choice for passwords, even with a
   salt?

Docs: https://argon2-cffi.readthedocs.io/en/stable/api.html

## Stage 2: Add test coverage

`tests/conftest.py` gives every test a brand new app with an empty database
in a temporary file, so tests can't interfere with each other or with your
real data. The `client` fixture sends requests to the app without starting a
server.

Run the tests with:

```bash
pytest
```

Add tests to `tests/test_app.py` that check:

- Signing up a new user returns `201`.
- Signing up with a username that's taken returns `409`.
- Logging in with the right username and password returns `200`.
- Logging in with the wrong password returns `401`.
- Logging in as a user who doesn't exist returns `401`.
- The password stored in the database is **not** the cleartext password, and
  starts with `$argon2id$`. (Hint: use the `app` fixture and
  `with app.app_context():` so you can call `get_db()` in a test.)
- Two users with the same password get different stored hashes.

Then measure your coverage:

```bash
pip install pytest-cov
pytest --cov=passwords --cov-report=term-missing
```

Get `passwords/__init__.py` to 100% line coverage. The `Missing` column tells
you which lines no test runs.

Stretch: check that a test would actually catch a bug. Break the app on
purpose (for example, make `login()` always return `200`) and confirm that at
least one test fails. Then put it back.

## Stage 3: Deploy to the cloud

Now put the app on a real server with a public IP address. You'll submit
its public URL (a bare IP address is fine, no domain needed).

**We recommend Azure for Students**
(https://azure.microsoft.com/free/students/). Sign up with your
`@uchicago.edu` email to get $100 in credit, with no credit card. Do this
early: account signup and verification can take up to a day.

AWS (EC2, https://aws.amazon.com/free/) and GCP (Compute Engine,
https://cloud.google.com/free) also work, but they usually ask for a credit
card.

Free tiers and credits change often, so read your provider's current terms.
**Use the smallest instance size**, and stop or delete the instance after
this lab is graded so you aren't billed.

### 3.1 Create the instance

- Create a Linux VM (Ubuntu 24.04 LTS is a good choice) with the smallest
  free-tier-eligible size.
- Create or upload an SSH key pair, and keep the private key somewhere safe
  (`chmod 400` it on Mac or Linux).
- Allow inbound traffic on port **22** (SSH) and port **8000** (our app). On
  Azure this is the VM's *network security group*. On AWS it's the instance's
  *security group*. On GCP it's a *VPC firewall rule*. **This is where most
  people get stuck.** If gunicorn is running but your browser just spins
  until it times out, the port probably isn't open.
- SSH in: `ssh -i path/to/key.pem ubuntu@<public-ip>` (the username depends
  on the image and provider: `ubuntu` on AWS, whatever you chose on Azure and
  GCP).

### 3.2 Add a WSGI entry point

`flask run` starts a development server: it handles one request at a time,
and isn't built to be secure or fast. In production we use a WSGI server
instead. We'll use **gunicorn**, which runs several worker processes that each
call into our Flask app.

- Add `gunicorn` to `requirements.txt`.
- Create `wsgi.py` in this folder that builds the app with `create_app()` and
  names it `app`. gunicorn will import it.
- Note that gunicorn doesn't run on Windows. If you're on Windows, test this
  step on the server (or in WSL).

### 3.3 Run it on the server

- Copy this folder to the server. `scp -r -i path/to/key.pem lab-9 ubuntu@<public-ip>:~/`
  works, or `git clone` it if your repository is reachable from the server.
  Don't copy your `.venv` or `instance/` folders.
- On the server, install Python's venv support
  (`sudo apt update && sudo apt install -y python3-venv`), make a virtual
  environment, install the requirements, and run `init-db`.
- Start gunicorn listening on all interfaces:

  ```bash
  gunicorn --workers 2 --bind 0.0.0.0:8000 wsgi:app
  ```

- Visit `http://<public-ip>:8000` from your laptop. Sign up and log in.

### 3.4 Keep it running

When you close your SSH session, gunicorn stops. Write a **systemd** service
file at `/etc/systemd/system/lab9.service` that starts gunicorn from your
virtual environment, then:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now lab9
sudo systemctl status lab9
```

Log out, reboot the instance, and check that the app comes back on its own.

Stretch goals:

- Put **nginx** in front of gunicorn so the app is served on port 80, and
  nginx serves `/static/` directly.
- Add **HTTPS**. Right now your passwords cross the internet in cleartext,
  even though they're hashed in the database. Caddy (https://caddyserver.com)
  can get a free Let's Encrypt certificate automatically. If you don't own a
  domain, a hostname like `<your-ip-with-dashes>.sslip.io` points at your IP.

### Submit

Add a `DEPLOYMENT.md` to this folder with:

- Your provider and your app's public URL.
- A screenshot of the app running at that URL.
- Your `wsgi.py` and `lab9.service` (or nginx config), plus a short list of
  the commands you ran on the server.

Keep the instance running until this lab is graded, then stop or delete it
so it doesn't use up your credits.

Only if your cloud account doesn't come through in time: run gunicorn on your
own machine (Mac, Linux, or WSL), and say in `DEPLOYMENT.md` what happened with
your account and which steps you would take on a real server.

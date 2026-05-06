# Shopping List Manager

A fully functional Shopping List Manager prototype built with Python (Flask) and SQLite, featuring a retro Windows 98 aesthetic.

## Features
- **User Authentication:** Registration, Login, Logout using bcrypt.
- **List Management:** Create, rename, delete, and view multiple shopping lists.
- **Item Management:** Add, delete, and toggle completion status of items within a list. Items are sorted automatically (completed items at the bottom).
- **Windows 98 UI:** A nostalgic, responsive interface without modern frontend frameworks.

## Installation and Running Locally

1. **Clone or Download** this directory.
2. **Set up a Virtual Environment** (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```
3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Run the Application**:
   ```bash
   python app.py
   ```
   The SQLite database (`sqlite.db`) will be automatically created on the first run.
5. **Access the App**: Open your browser and navigate to `http://127.0.0.1:5000`.

## Security Measures Implemented
This application has been built with the following security considerations (NFRs and Graded Security):
- **SQL Injection Prevention:** Parameterized queries (`?`) are used exclusively in `database.py`. No string concatenation is used for SQL.
- **Cross-Site Scripting (XSS) Prevention:** Flask's Jinja2 template engine auto-escapes all HTML output by default.
- **Broken Access Control (BAC):** Every single endpoint that fetches, modifies, or deletes a list or item verifies that the currently logged-in user (`session['user_id']`) is the owner of the resource.
- **Session Security:** `Flask-Session` is used to store session data server-side. Cookies are configured with `HttpOnly` and `SameSite=Lax`.
- **Brute Force Protection:** IP addresses and usernames are tracked for failed login attempts. An account/IP is locked for 15 minutes after 5 failed attempts.
- **Secure Password Hashing:** Passwords are hashed using `bcrypt` with a high cost factor (12). Passwords are never stored in plain text. A client-side strength indicator enforces complexity awareness.

> **Note for Production (HTTPS):** Deploy this application behind HTTPS in production. Make sure to uncomment or set `app.config['SESSION_COOKIE_SECURE'] = True` in `app.py` when running on a secure domain to ensure session cookies are only transmitted over encrypted connections.

## Default Test Credentials
There are no default credentials as the database starts empty. 
To test, click on the **Register** tab on the home screen, create an account, and log in.

## Known Limitations
- The application relies on `bcrypt` which may require C/Rust build tools on some Windows environments during installation.
- Item editing (Name, Quantity, Category) is currently handled via deleting and recreating, or simple status toggling, to maintain a clean UI without complex JavaScript modal overlays.

Enjoy the retro experience!
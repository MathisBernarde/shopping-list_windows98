import functools
import re
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from flask import (
    Blueprint, flash, g, redirect, render_template, request, session, url_for
)
from database import get_db, query_db, execute_db

bp = Blueprint('auth', __name__, url_prefix='/auth')

def is_valid_email(email):
    return re.match(r"[^@]+@[^@]+\.[^@]+", email)

def check_brute_force(ip_address, username):
    # Lock account for 15 min after 5 failures
    fifteen_mins_ago = (datetime.now() - timedelta(minutes=15)).strftime('%Y-%m-%d %H:%M:%S')
    
    attempts = query_db(
        "SELECT COUNT(*) as count FROM login_attempts WHERE (ip_address = ? OR username = ?) AND attempt_time > ?",
        (ip_address, username, fifteen_mins_ago),
        one=True
    )
    
    if attempts and attempts['count'] >= 5:
        return True
    return False

def record_failed_login(ip_address, username):
    execute_db(
        "INSERT INTO login_attempts (ip_address, username) VALUES (?, ?)",
        (ip_address, username)
    )

def clear_failed_logins(ip_address, username):
    execute_db(
        "DELETE FROM login_attempts WHERE ip_address = ? OR username = ?",
        (ip_address, username)
    )

@bp.route('/register', methods=('GET', 'POST'))
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        
        error = None

        if not username:
            error = 'Username is required.'
        elif not password or len(password) < 8:
            error = 'Password must be at least 8 characters long.'
        elif not email or not is_valid_email(email):
            error = 'Valid email is required.'
            
        if error is None:
            # Check if user exists
            existing = query_db("SELECT user_id FROM users WHERE username = ? OR email = ?", (username, email), one=True)
            if existing:
                error = 'Username or email already registered.'
            else:
                # Hash password with pbkdf2:sha256
                hashed = generate_password_hash(password, method='pbkdf2:sha256', salt_length=16)
                
                execute_db(
                    "INSERT INTO users (username, password, email) VALUES (?, ?, ?)",
                    (username, hashed, email)
                )
                flash('Registration successful! Please log in.', 'success')
                return redirect(url_for('auth.login'))

        flash(error, 'error')

    return render_template('login.html', active_tab='register')

@bp.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        ip_address = request.remote_addr
        
        if check_brute_force(ip_address, username):
            flash('Too many failed attempts. Please try again in 15 minutes.', 'error')
            return render_template('login.html', active_tab='login')

        user = query_db('SELECT * FROM users WHERE username = ?', (username,), one=True)

        if user is None:
            record_failed_login(ip_address, username)
            flash('Incorrect username or password.', 'error')
        elif not check_password_hash(user['password'], password):
            record_failed_login(ip_address, username)
            flash('Incorrect username or password.', 'error')
        else:
            # Login success
            clear_failed_logins(ip_address, username)
            session.clear()
            session['user_id'] = user['user_id']
            session['username'] = user['username']
            return redirect(url_for('dashboard'))

    return render_template('login.html', active_tab='login')

@bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))

def login_required(view):
    @functools.wraps(view)
    def wrapped_view(*args, **kwargs):
        if session.get('user_id') is None:
            return redirect(url_for('auth.login'))
        return view(*args, **kwargs)
    return wrapped_view

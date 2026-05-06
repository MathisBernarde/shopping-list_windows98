import os
from flask import Flask, redirect, render_template, request, session, url_for, flash
from flask_session import Session
from database import init_db, get_db, close_connection, query_db, execute_db
import auth

app = Flask(__name__)

# Security config
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev_secret_key')
app.config['SESSION_TYPE'] = 'filesystem'
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
# In production, set app.config['SESSION_COOKIE_SECURE'] = True
app.config['SESSION_COOKIE_NAME'] = 'shopping_session'

Session(app)

app.register_blueprint(auth.bp)
app.teardown_appcontext(close_connection)

@app.before_request
def make_session_permanent():
    session.permanent = True

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('auth.login'))

@app.route('/dashboard')
@auth.login_required
def dashboard():
    user_id = session['user_id']
    lists = query_db(
        '''
        SELECT l.*, 
               (SELECT COUNT(*) FROM items WHERE list_id = l.list_id) as total_items,
               (SELECT COUNT(*) FROM items WHERE list_id = l.list_id AND is_done = 1) as done_items
        FROM lists l 
        WHERE l.user_id = ?
        ORDER BY l.creation_date DESC
        ''',
        (user_id,)
    )
    return render_template('dashboard.html', lists=lists)

@app.route('/list/new', methods=['POST'])
@auth.login_required
def new_list():
    title = request.form.get('title')
    color = request.form.get('color', '#c0c0c0')
    if not title:
        flash('List title is required.', 'error')
    else:
        execute_db(
            "INSERT INTO lists (user_id, title, color) VALUES (?, ?, ?)",
            (session['user_id'], title, color)
        )
        flash('List created.', 'success')
    return redirect(url_for('dashboard'))

@app.route('/list/<int:list_id>')
@auth.login_required
def view_list(list_id):
    # Verify ownership (Broken Access Control check)
    lst = query_db("SELECT * FROM lists WHERE list_id = ? AND user_id = ?", (list_id, session['user_id']), one=True)
    if not lst:
        flash("You do not have permission to view this list or it does not exist.", "error")
        return redirect(url_for('dashboard')), 403

    items = query_db("SELECT * FROM items WHERE list_id = ? ORDER BY is_done ASC, item_id DESC", (list_id,))
    return render_template('list_view.html', lst=lst, items=items)

@app.route('/list/<int:list_id>/edit', methods=['POST'])
@auth.login_required
def edit_list(list_id):
    title = request.form.get('title')
    if title:
        # Verify ownership
        lst = query_db("SELECT list_id FROM lists WHERE list_id = ? AND user_id = ?", (list_id, session['user_id']), one=True)
        if lst:
            execute_db("UPDATE lists SET title = ? WHERE list_id = ?", (title, list_id))
    return redirect(url_for('view_list', list_id=list_id))

@app.route('/list/<int:list_id>/delete', methods=['POST'])
@auth.login_required
def delete_list(list_id):
    # Verify ownership
    lst = query_db("SELECT list_id FROM lists WHERE list_id = ? AND user_id = ?", (list_id, session['user_id']), one=True)
    if lst:
        execute_db("DELETE FROM lists WHERE list_id = ?", (list_id,))
        flash('List deleted.', 'success')
    return redirect(url_for('dashboard'))

@app.route('/list/<int:list_id>/item/new', methods=['POST'])
@auth.login_required
def new_item(list_id):
    name = request.form.get('name')
    quantity = request.form.get('quantity')
    category = request.form.get('category')
    due_date = request.form.get('due_date')
    
    # BAC
    lst = query_db("SELECT list_id FROM lists WHERE list_id = ? AND user_id = ?", (list_id, session['user_id']), one=True)
    if not lst:
        return "Forbidden", 403

    if name:
        execute_db(
            "INSERT INTO items (list_id, name, quantity, category, due_date) VALUES (?, ?, ?, ?, ?)",
            (list_id, name, quantity, category, due_date)
        )
    return redirect(url_for('view_list', list_id=list_id))

@app.route('/item/<int:item_id>/toggle', methods=['POST'])
@auth.login_required
def toggle_item(item_id):
    # Get item and verify list ownership
    item = query_db(
        "SELECT i.list_id, i.is_done FROM items i JOIN lists l ON i.list_id = l.list_id WHERE i.item_id = ? AND l.user_id = ?",
        (item_id, session['user_id']), one=True
    )
    if item:
        new_state = 0 if item['is_done'] else 1
        execute_db("UPDATE items SET is_done = ? WHERE item_id = ?", (new_state, item_id))
        return redirect(url_for('view_list', list_id=item['list_id']))
    return "Forbidden", 403

@app.route('/item/<int:item_id>/edit', methods=['POST'])
@auth.login_required
def edit_item(item_id):
    name = request.form.get('name')
    quantity = request.form.get('quantity')
    category = request.form.get('category')
    due_date = request.form.get('due_date')
    
    item = query_db(
        "SELECT i.list_id FROM items i JOIN lists l ON i.list_id = l.list_id WHERE i.item_id = ? AND l.user_id = ?",
        (item_id, session['user_id']), one=True
    )
    if item and name:
        execute_db(
            "UPDATE items SET name = ?, quantity = ?, category = ?, due_date = ? WHERE item_id = ?",
            (name, quantity, category, due_date, item_id)
        )
        return redirect(url_for('view_list', list_id=item['list_id']))
    return "Forbidden", 403

@app.route('/item/<int:item_id>/delete', methods=['POST'])
@auth.login_required
def delete_item(item_id):
    item = query_db(
        "SELECT i.list_id FROM items i JOIN lists l ON i.list_id = l.list_id WHERE i.item_id = ? AND l.user_id = ?",
        (item_id, session['user_id']), one=True
    )
    if item:
        execute_db("DELETE FROM items WHERE item_id = ?", (item_id,))
        return redirect(url_for('view_list', list_id=item['list_id']))
    return "Forbidden", 403

@app.route('/list/<int:list_id>/clear-done', methods=['POST'])
@auth.login_required
def clear_done(list_id):
    lst = query_db("SELECT list_id FROM lists WHERE list_id = ? AND user_id = ?", (list_id, session['user_id']), one=True)
    if lst:
        execute_db("DELETE FROM items WHERE list_id = ? AND is_done = 1", (list_id,))
    return redirect(url_for('view_list', list_id=list_id))

if __name__ == '__main__':
    if not os.path.exists('sqlite.db'):
        with app.app_context():
            init_db()
    app.run(debug=True)

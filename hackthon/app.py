from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# -----------------------------
# DATABASE CONNECTION FUNCTION
# -----------------------------
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# -----------------------------
# DATABASE INITIALIZATION
# -----------------------------
def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS leaves (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            reason TEXT NOT NULL,
            from_date TEXT NOT NULL,
            to_date TEXT NOT NULL,
            status TEXT DEFAULT 'Pending'
        )
    """)
    conn.commit()
    conn.close()

# Call this once when app starts
init_db()

# -----------------------------
# HOME PAGE
# -----------------------------
@app.route('/')
def index():
    return render_template('index.html')

# -----------------------------
# APPLY LEAVE
# -----------------------------
@app.route('/apply', methods=['GET', 'POST'])
def apply():
    if request.method == 'POST':
        name = request.form['name']
        reason = request.form['reason']
        from_date = request.form['from_date']
        to_date = request.form['to_date']

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO leaves (name, reason, from_date, to_date) VALUES (?, ?, ?, ?)",
            (name, reason, from_date, to_date)
        )
        conn.commit()
        conn.close()

        return redirect(url_for('index'))

    return render_template('apply.html')

# -----------------------------
# ADMIN PANEL
# -----------------------------
@app.route('/admin')
def admin():
    conn = get_db_connection()
    leaves = conn.execute("SELECT * FROM leaves ORDER BY id DESC").fetchall()
    conn.close()

    return render_template('admin.html', leaves=leaves)

# -----------------------------
# APPROVE LEAVE
# -----------------------------
@app.route('/approve/<int:id>')
def approve(id):
    conn = get_db_connection()
    conn.execute("UPDATE leaves SET status = 'Approved' WHERE id = ?", (id,))
    conn.commit()
    conn.close()

    return redirect(url_for('admin'))

# -----------------------------
# REJECT LEAVE
# -----------------------------
@app.route('/reject/<int:id>')
def reject(id):
    conn = get_db_connection()
    conn.execute("UPDATE leaves SET status = 'Rejected' WHERE id = ?", (id,))
    conn.commit()
    conn.close()

    return redirect(url_for('admin'))

# -----------------------------
# DELETE LEAVE (OPTIONAL)
# -----------------------------
@app.route('/delete/<int:id>')
def delete(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM leaves WHERE id = ?", (id,))
    conn.commit()
    conn.close()

    return redirect(url_for('admin'))

# -----------------------------
# RUN APPLICATION
# -----------------------------
if __name__ == '__main__':
    app.run(debug=True)
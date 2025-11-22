from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"

# Database filename (you can change this to an absolute path if needed)
DB_NAME = "gym.db"

# 🧩 Ensure Database Exists
def init_db():
    print(f"Database path: {DB_NAME}")  # Debugging line
    # Ensure the directory exists before trying to connect to the DB
    db_folder = os.path.dirname(DB_NAME)
    if db_folder and not os.path.exists(db_folder):
        print(f"Creating directory for DB: {db_folder}")  # Debugging line
        os.makedirs(db_folder)  # Create the directory if it doesn't exist

    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()

        # Users table (for login/register)
        c.execute('''CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE NOT NULL,
                        password TEXT NOT NULL
                    )''')

        # Members table
        c.execute('''CREATE TABLE IF NOT EXISTS members (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        age INTEGER,
                        gender TEXT,
                        plan TEXT,
                        start_date TEXT,
                        end_date TEXT
                    )''')

        conn.commit()
        conn.close()
    except sqlite3.OperationalError as e:
        print(f"Error initializing the database: {e}")

# 🏠 Home / Dashboard
@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM members")
    total_members = c.fetchone()[0]

    total_male = total_members // 2
    total_female = total_members - total_male
    total_expired = total_members // 3
    conn.close()

    return render_template('index.html',
                           total_members=total_members,
                           total_male=total_male,
                           total_female=total_female,
                           total_expired=total_expired)

# 🧍 Register
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
            flash('✅ Registration successful! You can now log in.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('⚠️ Username already exists. Try a different one.', 'danger')
        finally:
            conn.close()

    return render_template('register.html')

# 🔐 Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT id FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            session['user_id'] = user[0]
            flash('Welcome back, ' + username + '!', 'success')
            return redirect(url_for('index'))
        else:
            flash('❌ Invalid username or password', 'danger')

    return render_template('login.html')

# 🚪 Logout
@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

# ➕ Add Member
@app.route('/add', methods=['GET', 'POST'])
def add():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        gender = request.form['gender']
        plan = request.form['plan']
        start_date = request.form['start_date']
        end_date = request.form['end_date']

        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("INSERT INTO members (name, age, gender, plan, start_date, end_date) VALUES (?, ?, ?, ?, ?, ?)",
                  (name, age, gender, plan, start_date, end_date))
        conn.commit()
        conn.close()

        flash('✅ Member added successfully!', 'success')
        return redirect(url_for('index'))

    return render_template('add.html')

# 📋 View Members (List)
@app.route('/members')
def members():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM members")
    members = c.fetchall()
    conn.close()

    return render_template('members.html', members=members)

# 🗑️ Delete Member
@app.route('/delete/<int:id>')
def delete(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM members WHERE id=?", (id,))
    conn.commit()
    conn.close()

    flash('🗑️ Member deleted successfully.', 'warning')
    return redirect(url_for('members'))

# 🔍 View Single Member Details
@app.route('/member/<int:id>')
def view_member(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM members WHERE id=?", (id,))
    member = c.fetchone()
    conn.close()

    if not member:
        flash("Member not found.", "danger")
        return redirect(url_for('members'))

    return render_template('view_member.html', member=member)


# 🧱 Run App
if __name__ == "__main__":
    # Initialize database if it doesn't exist
    if not os.path.exists(DB_NAME):
        init_db()
    else:
        init_db()  # You can remove this else part, since init_db() is called anyway.

    app.run(debug=True)


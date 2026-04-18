from flask import Flask, render_template, request, redirect, url_for, session
import psycopg2

app = Flask(__name__)
app.secret_key = "anecdote_secret_key_123" 

def get_db_connection():
    conn = psycopg2.connect(
        database="anecdote_db",
        user="postgres",
        password="YOUR_PASSWORD", 
        host="localhost",
        port="5432"
    )
    return conn

@app.route("/")
def index():
    if 'username' not in session:
        return redirect(url_for('login_page'))
    return render_template("index.html")

@app.route("/share")
def share_page():
    if 'username' not in session:
        return redirect(url_for('login_page'))
    return render_template("share.html")

@app.route("/explore")
def explore_page():
    if 'username' not in session:
        return redirect(url_for('login_page'))
    
    search_query = request.args.get('search', '')
    conn = get_db_connection()
    cur = conn.cursor()
    
    if search_query:
        cur.execute("SELECT * FROM reviews WHERE movie_name ILIKE %s OR posted_by ILIKE %s ORDER BY id DESC", 
                    (f'%{search_query}%', f'%{search_query}%'))
    else:
        cur.execute("SELECT * FROM reviews ORDER BY id DESC")
        
    reviews = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("explore.html", reviews=reviews)

@app.route("/signup", methods=["POST"])
def signup():
    u_name = request.form['u_name']
    u_email = request.form['u_email']
    u_pw = request.form['u_pw']
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Validation: Check if email or username already exists
    cur.execute("SELECT * FROM users WHERE email = %s OR username = %s", (u_email, u_name))
    existing_user = cur.fetchone()
    
    if existing_user:
        cur.close()
        conn.close()
        return "Error: Username or Email already registered. <a href='/signup_page'>Try again</a>"
    
    cur.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)", (u_name, u_email, u_pw))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for('login_page'))

@app.route("/add_review", methods=["POST"])
def add_review():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))

    m_name = request.form['m_name']
    m_rating = request.form['m_rating']
    m_review = request.form['m_review']
    u_id = session.get('user_id') 
    u_name = session.get('username')

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO reviews (movie_name, rating, review_text, posted_by, user_id) VALUES (%s, %s, %s, %s, %s)", 
                (m_name, m_rating, m_review, u_name, u_id))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for('explore_page'))

@app.route("/delete_review/<int:review_id>")
def delete_review(review_id):
    if 'user_id' not in session:
        return redirect(url_for('login_page'))

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM reviews WHERE id = %s AND user_id = %s", (review_id, session['user_id']))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for('explore_page'))

@app.route("/login_page")
def login_page():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    l_email = request.form['l_email']
    l_pw = request.form['l_pw']
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE email = %s AND password = %s", (l_email, l_pw))
    user = cur.fetchone()
    cur.close()
    conn.close()
    if user:
        session['user_id'] = user[0]
        session['username'] = user[1]
        return redirect(url_for('index'))
    return "Invalid. <a href='/login_page'>Try again</a>"

@app.route("/signup_page")
def signup_page():
    return render_template("signup2.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('login_page'))

if __name__ == "__main__":
    app.run(debug=True)
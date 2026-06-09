from flask import Flask, render_template, request, redirect, session, jsonify
import sqlite3

app = Flask(__name__)
app.secret_key = "blog123"

def connect_db():
    conn = sqlite3.connect("blog.db")
    conn.row_factory = sqlite3.Row
    return conn

# Create Tables
conn = connect_db()
conn.execute('''
CREATE TABLE IF NOT EXISTS users(
id INTEGER PRIMARY KEY AUTOINCREMENT,
username TEXT UNIQUE,
password TEXT)
''')

conn.execute('''
CREATE TABLE IF NOT EXISTS posts(
id INTEGER PRIMARY KEY AUTOINCREMENT,
title TEXT,
content TEXT,
user TEXT)
''')

conn.execute('''
CREATE TABLE IF NOT EXISTS comments(
id INTEGER PRIMARY KEY AUTOINCREMENT,
post_id INTEGER,
user TEXT,
comment TEXT)
''')
conn.commit()
conn.close()

# Register
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        user = request.form['username']
        pwd = request.form['password']

        conn = connect_db()
        conn.execute(
            "INSERT INTO users(username,password) VALUES(?,?)",
            (user,pwd)
        )
        conn.commit()
        conn.close()
        return redirect('/login')

    return render_template('register.html')

# Login
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = request.form['username']
        pwd = request.form['password']

        conn = connect_db()
        data = conn.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (user,pwd)
        ).fetchone()

        if data:
            session['user'] = user
            return redirect('/')

    return render_template('login.html')

# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

# Home
@app.route('/')
def home():
    conn = connect_db()
    posts = conn.execute("SELECT * FROM posts").fetchall()

    comments = conn.execute("""
        SELECT comments.*, posts.id as pid
        FROM comments
        JOIN posts ON comments.post_id = posts.id
    """).fetchall()

    conn.close()

    return render_template(
        'home.html',
        posts=posts,
        comments=comments,
        user=session.get('user')
    )

# Create Post
@app.route('/create', methods=['GET','POST'])
def create():
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']

        conn = connect_db()
        conn.execute(
            "INSERT INTO posts(title,content,user) VALUES(?,?,?)",
            (title,content,session['user'])
        )
        conn.commit()
        conn.close()

        return redirect('/')

    return render_template('create_post.html')

# Edit Post
@app.route('/edit/<int:id>', methods=['GET','POST'])
def edit(id):
    conn = connect_db()

    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']

        conn.execute(
            "UPDATE posts SET title=?,content=? WHERE id=?",
            (title,content,id)
        )
        conn.commit()
        conn.close()
        return redirect('/')

    post = conn.execute(
        "SELECT * FROM posts WHERE id=?",
        (id,)
    ).fetchone()

    conn.close()

    return render_template(
        'edit_post.html',
        post=post
    )

# Delete Post
@app.route('/delete/<int:id>')
def delete(id):
    conn = connect_db()
    conn.execute("DELETE FROM posts WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/')

# Comment
@app.route('/comment/<int:id>', methods=['POST'])
def comment(id):
    text = request.form['comment']

    conn = connect_db()
    conn.execute(
        "INSERT INTO comments(post_id,user,comment) VALUES(?,?,?)",
        (id,session['user'],text)
    )
    conn.commit()
    conn.close()

    return redirect('/')

# REST API
@app.route('/api/posts')
def api_posts():
    conn = connect_db()
    posts = conn.execute("SELECT * FROM posts").fetchall()
    return jsonify([dict(i) for i in posts])

if __name__ == '__main__':
    app.run(debug=True)
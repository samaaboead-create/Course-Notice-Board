from flask import Flask, request, render_template_string, redirect, url_for
import psycopg2
from datetime import datetime

app = Flask(__name__)

DB_CONFIG = {
    "host": "localhost",
    "database": "noticeboard",
    "user": "noticeboard",
    "password": "noticeboard123"
}

def get_db():
    return psycopg2.connect(**DB_CONFIG)

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS announcements (
            id SERIAL PRIMARY KEY,
            title VARCHAR(200) NOT NULL,
            content TEXT NOT NULL,
            author VARCHAR(100) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Course Notice Board</title>
    <style>
        body { font-family: Arial; max-width: 800px; margin: 40px auto; padding: 20px; }
        .ann { border: 1px solid #ddd; padding: 15px; margin-bottom: 15px; border-radius: 8px; }
        form { background: #f9f9f9; padding: 20px; border-radius: 8px; margin-bottom: 30px; }
        input, textarea { width: 100%; padding: 8px; margin: 5px 0 15px; box-sizing: border-box; }
        button { background: #4CAF50; color: white; padding: 10px 20px; border: none; cursor: pointer; border-radius: 4px; }
        button:hover { background: #45a049; }
    </style>
</head>
<body>
    <h1>Course Notice Board</h1>
    
    <form method="POST" action="/add">
        <h3>Post New Announcement (Instructor)</h3>
        <label>Title:</label>
        <input type="text" name="title" required>
        <label>Content:</label>
        <textarea name="content" rows="4" required></textarea>
        <label>Author:</label>
        <input type="text" name="author" value="Instructor" required>
        <button type="submit">Post Announcement</button>
    </form>

    <h2>Announcements</h2>
    {% for a in announcements %}
    <div class="ann">
        <h3>{{ a[1] }}</h3>
        <p>{{ a[2] }}</p>
        <small>By {{ a[3] }} — {{ a[4] }}</small>
    </div>
    {% else %}
    <p>No announcements yet.</p>
    {% endfor %}
</body>
</html>
"""

@app.route("/")
def index():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, title, content, author, created_at FROM announcements ORDER BY created_at DESC")
    announcements = cur.fetchall()
    cur.close()
    conn.close()
    return render_template_string(HTML, announcements=announcements)

@app.route("/add", methods=["POST"])
def add():
    title = request.form["title"]
    content = request.form["content"]
    author = request.form["author"]
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO announcements (title, content, author) VALUES (%s, %s, %s)",
        (title, content, author)
    )
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)

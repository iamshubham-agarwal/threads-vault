from flask import Flask, jsonify, send_from_directory
import sqlite3
import os


app = Flask(__name__)


DB = "database/threads_knowledge.db"


@app.route("/")
def home():
    return send_from_directory(
        "dashboard",
        "index.html"
    )


@app.route("/<path:filename>")
def dashboard_files(filename):

    return send_from_directory(
        "dashboard",
        filename
    )


@app.route("/api/posts")
def posts():

    conn = sqlite3.connect(DB)

    rows = conn.execute("""
SELECT
    p.id,
    p.username,
    p.url,
    c.content,

    GROUP_CONCAT(DISTINCT cat.name) AS categories,

    CASE
        WHEN MAX(f.post_id) IS NULL THEN 0
        ELSE 1
    END AS favorite

FROM posts p

LEFT JOIN clean_content_v2 c
    ON p.id = c.post_id

LEFT JOIN post_categories pc
    ON p.id = pc.post_id

LEFT JOIN categories cat
    ON pc.category_id = cat.id

LEFT JOIN favorites f
    ON p.id = f.post_id

GROUP BY
    p.id,
    p.username,
    p.url,
    c.content

ORDER BY p.id
    """).fetchall()

    conn.close()

    data = []

    for r in rows:

        data.append({

            "id": r[0],

            "username": r[1],

            "url": r[2],

            "content": r[3] or "",

            "categories": r[4].split(",") if r[4] else [],

            "favorite": bool(r[5])

        })

    return jsonify(data)

@app.route("/media/<path:file>")
def media(file):

    return send_from_directory(
        os.path.expanduser(
            "~/Threads_Archive/media/images"
        ),
        file
    )

@app.route("/api/stats")
def stats():

    conn = sqlite3.connect(DB)

    total = conn.execute("""
    SELECT COUNT(*) FROM posts
    """).fetchone()[0]


    categories = conn.execute("""
    SELECT 
        c.name,
        COUNT(*)
    FROM post_categories pc
    JOIN categories c
    ON pc.category_id=c.id
    GROUP BY c.name
    """).fetchall()


    tools = conn.execute("""
    SELECT 
        tool,
        COUNT(*)
    FROM tools
    GROUP BY tool
    ORDER BY COUNT(*) DESC
    LIMIT 10
    """).fetchall()


    conn.close()


    return jsonify({
        "total_posts": total,
        "categories": dict(categories),
        "tools": dict(tools)
    })
@app.post("/api/favorite/<int:post_id>")
def toggle_favorite(post_id):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    exists = cur.execute(
        "SELECT 1 FROM favorites WHERE post_id=?",
        (post_id,)
    ).fetchone()

    if exists:
        cur.execute(
            "DELETE FROM favorites WHERE post_id=?",
            (post_id,)
        )
        favorite = False
    else:
        cur.execute(
            "INSERT INTO favorites(post_id) VALUES(?)",
            (post_id,)
        )
        favorite = True

    conn.commit()
    conn.close()

    return {"favorite": favorite}


@app.get("/api/favorites")
def favorites():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    rows = cur.execute(
        "SELECT post_id FROM favorites"
    ).fetchall()

    conn.close()

    return {
        "favorites": [r[0] for r in rows]
    }


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )

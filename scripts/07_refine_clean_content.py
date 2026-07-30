import sqlite3


DB = "database/threads_knowledge.db"


conn = sqlite3.connect(DB)

cur = conn.cursor()


cur.execute("""
CREATE TABLE IF NOT EXISTS clean_content_v2(
    post_id INTEGER PRIMARY KEY,
    content TEXT
)
""")


cur.execute("DELETE FROM clean_content_v2")


posts = cur.execute("""
SELECT 
    p.id,
    p.username,
    c.content
FROM posts p
JOIN clean_content c
ON p.id = c.post_id
""").fetchall()


remove = {
    "Spoiler",
    "Read more",
    "No replies yet",
    "Translate",
    "Copy Prompt",
    "Open Threads"
}


for pid, username, text in posts:

    lines = text.splitlines()

    result = []

    previous = ""


    for line in lines:

        s = line.strip()


        if not s:
            continue


        if s in remove:
            continue


        # remove repeated username labels
        if s == username:
            continue


        # remove duplicate consecutive lines
        if s == previous:
            continue


        result.append(line)

        previous = s


    cleaned = "\n".join(result).strip()


    cur.execute("""
    INSERT INTO clean_content_v2
    VALUES (?,?)
    """,
    (
        pid,
        cleaned
    ))



conn.commit()


count = cur.execute(
    "SELECT COUNT(*) FROM clean_content_v2"
).fetchone()[0]


conn.close()


print("Created:", count)

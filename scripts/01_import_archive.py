import sqlite3
import json
import os
import shutil


SOURCE = os.path.expanduser("~/Threads_Archive")

TARGET_DB = "database/threads_ai.db"


os.makedirs("database", exist_ok=True)


if os.path.exists(TARGET_DB):
    os.remove(TARGET_DB)


src = sqlite3.connect(
    os.path.join(
        SOURCE,
        "database/threads_clean.db"
    )
)

dst = sqlite3.connect(TARGET_DB)


dst.execute("""
CREATE TABLE posts (
    id INTEGER PRIMARY KEY,
    username TEXT,
    url TEXT,
    text TEXT
)
""")


rows = src.execute("""
SELECT id, username, url, text
FROM posts_clean
""").fetchall()


dst.executemany(
"""
INSERT INTO posts
VALUES (?,?,?,?)
""",
rows
)


dst.commit()


print("Imported posts:", len(rows))


# media mapping

with open(
    os.path.join(
        SOURCE,
        "media/mapping/media.json"
    ),
    encoding="utf-8"
) as f:
    media=json.load(f)


dst.execute("""
CREATE TABLE media (
    post_id INTEGER,
    image TEXT
)
""")


count=0

for pid,item in media.items():

    for img in item.get("images",[]):

        dst.execute(
        """
        INSERT INTO media
        VALUES (?,?)
        """,
        (int(pid),img)
        )

        count+=1


dst.commit()


print("Imported images:",count)

dst.close()
src.close()

print("DONE")

import sqlite3
import os
import json
import re


DB = "database/threads_knowledge.db"

SOURCE_DB = "database/threads_ai.db"


os.makedirs("database", exist_ok=True)


# recreate database
if os.path.exists(DB):
    os.remove(DB)


conn = sqlite3.connect(DB)

cur = conn.cursor()


cur.executescript("""

CREATE TABLE posts (
    id INTEGER PRIMARY KEY,
    username TEXT,
    url TEXT,
    text TEXT
);


CREATE TABLE categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE
);


CREATE TABLE post_categories (
    post_id INTEGER,
    category_id INTEGER
);


CREATE TABLE media (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER,
    image TEXT
);


CREATE TABLE tools (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER,
    tool TEXT
);

""")


# Import posts

source = sqlite3.connect(SOURCE_DB)


posts = source.execute("""
SELECT id, username, url, text
FROM posts
""").fetchall()


cur.executemany(
"""
INSERT INTO posts
VALUES (?,?,?,?)
""",
posts
)


print("Posts imported:", len(posts))


# Categories

cats = [
    "Image Prompt",
    "Video Prompt",
    "Design",
    "Business Idea",
    "AI Tool"
]


for c in cats:
    cur.execute(
        "INSERT INTO categories(name) VALUES (?)",
        (c,)
    )


cat_map = {}

for row in cur.execute(
    "SELECT id,name FROM categories"
):
    cat_map[row[1]]=row[0]


# classify posts

for pid,user,url,text in posts:

    t=text.lower()

    found=[]


    if any(x in t for x in [
        "prompt",
        "cinematic",
        "portrait",
        "dslr",
        "hyperrealistic"
    ]):
        found.append("Image Prompt")


    if any(x in t for x in [
        "sora",
        "kling",
        "veo",
        "runway",
        "video"
    ]):
        found.append("Video Prompt")


    if any(x in t for x in [
        "logo",
        "branding",
        "resume",
        "ui",
        "ux"
    ]):
        found.append("Design")


    if any(x in t for x in [
        "business",
        "automation",
        "workflow"
    ]):
        found.append("Business Idea")


    if any(x in t for x in [
        "chatgpt",
        "openai",
        "midjourney"
    ]):
        found.append("AI Tool")


    for f in found:

        cur.execute(
        """
        INSERT INTO post_categories
        VALUES (?,?)
        """,
        (
            pid,
            cat_map[f]
        )
        )


# detect tools

tools=[
    "ChatGPT",
    "Sora",
    "Kling",
    "Veo",
    "Runway",
    "Midjourney",
    "Claude",
    "Gemini"
]


for pid,user,url,text in posts:

    low=text.lower()

    for tool in tools:

        if tool.lower() in low:

            cur.execute(
            """
            INSERT INTO tools(post_id,tool)
            VALUES (?,?)
            """,
            (pid,tool)
            )


conn.commit()

source.close()
conn.close()


print("DONE")

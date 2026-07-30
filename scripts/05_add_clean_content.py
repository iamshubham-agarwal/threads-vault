import sqlite3
import os


DB = "database/threads_knowledge.db"
SOURCE = "prompts_ready"


conn = sqlite3.connect(DB)

cur = conn.cursor()


cur.execute("""
CREATE TABLE IF NOT EXISTS clean_content (
    post_id INTEGER PRIMARY KEY,
    content TEXT
)
""")


# temporary mapping:
# read cleaned markdown files and attach later
# this step only creates the structure


conn.commit()

print("clean_content table created")

conn.close()

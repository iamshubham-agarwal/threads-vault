import sqlite3
import re


DB = "database/threads_knowledge.db"


conn = sqlite3.connect(DB)
cur = conn.cursor()


cur.execute("DELETE FROM clean_content")


posts = cur.execute("""
SELECT id, username, text
FROM posts
""").fetchall()


remove_exact = {
    "AI Threads",
    "Top",
    "View activity",
    "Pinned",
    "AI info",
    "© 2026",
    "Threads Terms",
    "Privacy Policy",
    "Cookies Policy"
}


def clean(username, text):

    lines = text.splitlines()

    output = []

    started = False


    for line in lines:

        s=line.strip()


        # remove beginning metadata
        if not started:

            if (
                s == username
                or s == "AI Threads"
                or re.fullmatch(r"\d{1,3}[\d,.]*[KkMm]?\s+views", s)
                or re.fullmatch(r"\d{1,2}/\d{1,2}/\d{4}", s)
            ):
                continue


            started=True


        # stop comments
        if s.startswith("Reply to"):
            break


        if s in remove_exact:
            continue


        # engagement numbers
        if re.fullmatch(r"[\d,.KkMm/]+", s):
            continue


        output.append(line)


    return "\n".join(output).strip()



count=0


for pid,username,text in posts:

    cleaned=clean(username,text)

    cur.execute("""
    INSERT INTO clean_content
    VALUES (?,?)
    """,
    (pid,cleaned))

    count+=1


conn.commit()
conn.close()


print("Clean content created:",count)

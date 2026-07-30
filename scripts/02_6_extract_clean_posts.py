import sqlite3
import os
import re


DB="database/threads_ai.db"

OUT="prompts_clean_v2"

os.makedirs(OUT, exist_ok=True)


conn=sqlite3.connect(DB)


posts=conn.execute("""
SELECT id, username, url, text
FROM posts
""").fetchall()


categories={
"image_prompts":[],
"video_prompts":[],
"design_prompts":[],
"business_ideas":[],
"ai_tools":[]
}


def classify(text):

    t=text.lower()

    cats=[]

    if any(x in t for x in [
        "prompt",
        "cinematic",
        "portrait",
        "dslr",
        "hyperrealistic",
        "generate image",
        "transform this image"
    ]):
        cats.append("image_prompts")


    if any(x in t for x in [
        "sora",
        "veo",
        "kling",
        "runway",
        "video prompt",
        "animate"
    ]):
        cats.append("video_prompts")


    if any(x in t for x in [
        "resume",
        "logo",
        "branding",
        "ui",
        "ux",
        "poster"
    ]):
        cats.append("design_prompts")


    if any(x in t for x in [
        "business",
        "automation",
        "workflow",
        "client",
        "income"
    ]):
        cats.append("business_ideas")


    if any(x in t for x in [
        "chatgpt",
        "openai",
        "midjourney",
        "ai tool"
    ]):
        cats.append("ai_tools")


    return cats



for pid,user,url,text in posts:


    block=f"""
## @{user}

URL:
{url}

{text}

---

"""


    for c in classify(text):
        categories[c].append(block)



for name,items in categories.items():

    with open(
        f"{OUT}/{name}.md",
        "w",
        encoding="utf-8"
    ) as f:

        f.write(
            f"# {name.replace('_',' ').title()}\n\n"
        )

        for x in items:
            f.write(x)


    print(name,len(items))


print("DONE")

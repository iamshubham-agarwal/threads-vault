import sqlite3
import os
import re


DB = "database/threads_ai.db"


os.makedirs("prompts", exist_ok=True)


conn = sqlite3.connect(DB)


posts = conn.execute("""
SELECT id, username, url, text
FROM posts
""").fetchall()


categories = {
    "image_prompts": [],
    "video_prompts": [],
    "design_prompts": [],
    "business_ideas": [],
    "ai_tools": []
}


def add(cat, post):
    categories[cat].append(post)


for pid,user,url,text in posts:

    t=text.lower()


    item=f"""
## @{user}

URL:
{url}

{text}

---
"""


    # Image generation

    if any(x in t for x in [
        "prompt",
        "transform this image",
        "cinematic",
        "portrait",
        "dslr",
        "8k",
        "hyperrealistic"
    ]):
        add("image_prompts",item)



    # Video

    if any(x in t for x in [
        "sora",
        "veo",
        "kling",
        "runway",
        "video prompt",
        "camera movement"
    ]):
        add("video_prompts",item)



    # Design

    if any(x in t for x in [
        "resume",
        "portfolio",
        "ui",
        "ux",
        "branding",
        "poster"
    ]):
        add("design_prompts",item)



    # Business

    if any(x in t for x in [
        "business",
        "automation",
        "income",
        "workflow",
        "client"
    ]):
        add("business_ideas",item)



    # Tools

    if any(x in t for x in [
        "chatgpt",
        "midjourney",
        "openai",
        "ai tool",
        "tool"
    ]):
        add("ai_tools",item)



for filename,content in categories.items():

    path=f"prompts/{filename}.md"

    with open(path,"w",encoding="utf-8") as f:

        f.write(
            f"# {filename.replace('_',' ').title()}\n\n"
        )

        for item in content:
            f.write(item)


    print(filename,":",len(content))


print("DONE")

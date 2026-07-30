import sqlite3
import os
import re


DB="database/threads_ai.db"
OUT="prompts_final"

os.makedirs(OUT, exist_ok=True)


conn=sqlite3.connect(DB)

posts=conn.execute("""
SELECT id, username, url, text
FROM posts
ORDER BY id
""").fetchall()


categories={
    "image_prompts":[],
    "video_prompts":[],
    "design_prompts":[],
    "business_ideas":[],
    "ai_tools":[]
}


def clean_text(text):

    lines=text.splitlines()

    result=[]

    stop=False

    for line in lines:

        s=line.strip()


        # remove footer
        if s in [
            "© 2026",
            "Threads Terms",
            "Privacy Policy",
            "Cookies Policy"
        ]:
            continue


        # stop comments section
        if s.startswith("Reply to"):
            break


        # remove UI
        if s in [
            "Top",
            "View activity",
            "Pinned",
            "AI info"
        ]:
            continue


        # remove pure numbers
        if re.fullmatch(
            r"[\d,.KkMm/]+",
            s
        ):
            continue


        # remove spoiler markers
        if s.lower()=="spoiler":
            continue


        result.append(line)


    return "\n".join(result).strip()



def categories_for(text):

    t=text.lower()

    c=[]

    if any(x in t for x in [
        "prompt",
        "cinematic",
        "portrait",
        "dslr",
        "hyperrealistic",
        "transform this image"
    ]):
        c.append("image_prompts")


    if any(x in t for x in [
        "sora",
        "veo",
        "kling",
        "runway",
        "animation",
        "video"
    ]):
        c.append("video_prompts")


    if any(x in t for x in [
        "resume",
        "logo",
        "branding",
        "ui",
        "ux",
        "design"
    ]):
        c.append("design_prompts")


    if any(x in t for x in [
        "business",
        "automation",
        "workflow",
        "income"
    ]):
        c.append("business_ideas")


    if any(x in t for x in [
        "chatgpt",
        "openai",
        "midjourney",
        "ai tool"
    ]):
        c.append("ai_tools")


    return c



for pid,user,url,text in posts:

    cleaned=clean_text(text)

    block=f"""
## @{user}

URL:
{url}

{cleaned}

---

"""

    for c in categories_for(cleaned):
        categories[c].append(block)



for name,data in categories.items():

    with open(
        f"{OUT}/{name}.md",
        "w",
        encoding="utf-8"
    ) as f:

        f.write(
            f"# {name.replace('_',' ').title()}\n\n"
        )

        f.write("\n".join(data))


    print(name,len(data))


print("DONE")

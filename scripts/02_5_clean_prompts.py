import os
import re


SOURCE="prompts"
TARGET="prompts_clean"


os.makedirs(TARGET, exist_ok=True)


remove_lines = [
    "Top",
    "View activity",
    "Reply to",
    "Show more",
    "© 2026",
    "Threads Terms",
    "Privacy Policy",
    "Cookies Policy"
]


def clean(text):

    lines=text.splitlines()

    output=[]

    for line in lines:

        s=line.strip()


        if not s:
            output.append("")
            continue


        # remove known UI
        if any(x.lower() in s.lower()
               for x in remove_lines):
            continue


        # remove pure numbers
        if re.fullmatch(
            r"[\d,.KkMm]+",
            s
        ):
            continue


        output.append(line)


    return "\n".join(output)



for file in os.listdir(SOURCE):

    if not file.endswith(".md"):
        continue


    with open(
        os.path.join(SOURCE,file),
        encoding="utf-8"
    ) as f:
        data=f.read()


    cleaned=clean(data)


    with open(
        os.path.join(TARGET,file),
        "w",
        encoding="utf-8"
    ) as f:
        f.write(cleaned)


    print("Cleaned:",file)


print("DONE")

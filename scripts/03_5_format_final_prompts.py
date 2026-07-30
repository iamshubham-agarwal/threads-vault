import os

SOURCE = "prompts_final"
TARGET = "prompts_ready"

os.makedirs(TARGET, exist_ok=True)

for file in os.listdir(SOURCE):

    if not file.endswith(".md"):
        continue

    with open(
        os.path.join(SOURCE, file),
        encoding="utf-8"
    ) as f:
        lines = f.readlines()

    output = []
    previous = ""

    for line in lines:

        s = line.strip()

        # remove repeated Threads label
        if s == "AI Threads":
            continue

        # remove consecutive duplicate lines
        if s and s == previous:
            continue

        output.append(line)

        if s:
            previous = s

    with open(
        os.path.join(TARGET, file),
        "w",
        encoding="utf-8"
    ) as f:
        f.writelines(output)

    print("Formatted:", file)

print("DONE")

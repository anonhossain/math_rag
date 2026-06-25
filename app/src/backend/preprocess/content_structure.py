import json
import re
from pathlib import Path


# ----------------------------
# PARSE LOGIC
# ----------------------------
def parse_text_file(file_path):
    chapters = []

    current_chapter = None

    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    for line in lines:
        line = line.strip()

        if not line:
            continue

        # ----------------------------
        # CHECK IF CHAPTER LINE
        # Example: "1 Sets 1 3"
        # ----------------------------
        chapter_match = re.match(r"^(\d+)\s+(.*)\s+(\d+)$", line)

        if chapter_match:
            chapter_name = chapter_match.group(2).strip()
            page_num = int(chapter_match.group(3))

            current_chapter = {
                "chapter": chapter_name,
                "page": page_num,
                "topics": []
            }

            chapters.append(current_chapter)
            continue

        # ----------------------------
        # OTHERWISE IT IS TOPIC
        # Example: "Defining a Set 3"
        # ----------------------------
        topic_match = re.match(r"^(.*)\s+(\d+)$", line)

        if topic_match and current_chapter is not None:
            topic_name = topic_match.group(1).strip()
            page_num = int(topic_match.group(2))

            current_chapter["topics"].append({
                "topic": topic_name,
                "page": page_num
            })

    return chapters


# ----------------------------
# SAVE JSON
# ----------------------------
def convert(file_path, output_path):
    data = parse_text_file(file_path)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    print(f"✓ Saved structured JSON: {output_path}")


# # ----------------------------
# # RUN
# # ----------------------------
# if __name__ == "__main__":
#     input_file = r"C:\\files\\math_rag\\app\\output\\volume2\\content.txt"
#     output_file = r"C:\\files\\math_rag\\app\\output\\volume2\\content.json"

#     convert(input_file, output_file)

# Input:

# 1 Sets 1 3
# Defining a Set 3
# Element—Number of Elements in a Set 4
# Finite and Infinite Sets 4
# Null Set (or Empty Set) 5
# Universal Set 5
# Subset 5

# Output:
# [
#     {
#         "chapter": "Sets 1",
#         "page": 3,
#         "topics": [
#             {
#                 "topic": "Defining a Set",
#                 "page": 3
#             },
#             {
#                 "topic": "Element—Number of Elements in a Set",
#                 "page": 4
#             },
#             {
#                 "topic": "Subset",
#                 "page": 5
#             }
#         ]
#     }
# ]

###################### ####################### JSON OFFSET ADJUSTMENT #######################################################

import json
from pathlib import Path


def add_page_offset(obj, offset=23):
    """
    Recursively add offset to every 'page' field.
    """
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key == "page" and isinstance(value, int):
                obj[key] = value + offset
            else:
                add_page_offset(value, offset)

    elif isinstance(obj, list):
        for item in obj:
            add_page_offset(item, offset)


def process_json(input_file, output_file, offset=10):
    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    add_page_offset(data, offset)

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    print(f"✓ Saved: {output_path}")


if __name__ == "__main__":
    input_file = r"C:\\files\\math_rag\\app\\output\\volume2\\content.json"
    output_file = f"C:\\files\\math_rag\\app\\output\\volume2\\content_offset.json"

    process_json(input_file, output_file, offset=23)
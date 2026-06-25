import re
from pathlib import Path


def clean_markdown(text: str) -> str:
    """
    Clean MinerU Markdown for embedding / RAG.
    """

    # Remove image links
    text = re.sub(r'!\[.*?\]\(.*?\)', '', text)

    # Remove chunk separators like ===== chunk_1 =====
    text = re.sub(r'=+.*?=+', '', text)

    # Remove long separator lines
    text = re.sub(r'-{3,}', '', text)

    # Remove standalone page numbers
    text = re.sub(r'\n\s*\d+\s*\n', '\n', text)

    # Fix excessive whitespace
    text = re.sub(r'[ \t]+', ' ', text)

    # Collapse multiple blank lines
    text = re.sub(r'\n{3,}', '\n\n', text)

    return text.strip()


def clean_md_file(input_file: str, output_dir: str):
    """
    Clean a markdown file and save to output directory.

    Parameters:
        input_file (str): path to .md file
        output_dir (str): directory to save cleaned file
    """

    input_file = Path(input_file)
    output_dir = Path(output_dir)

    if not input_file.exists():
        raise FileNotFoundError(f"Input file not found: {input_file}")

    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / f"cleaned_{input_file.stem}.md"

    with open(input_file, "r", encoding="utf-8", errors="ignore") as f:
        raw_text = f.read()

    cleaned_text = clean_markdown(raw_text)

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(cleaned_text)

    print("✅ Markdown cleaned successfully")
    print(f"📁 Input : {input_file}")
    print(f"📁 Output: {output_file}")


####################################################### JSON CLEANING #######################################################

import json
from pathlib import Path


# ----------------------------
# REMOVE ONLY "bbox"
# ----------------------------
def remove_bbox(obj):
    if isinstance(obj, dict):
        if "bbox" in obj:
            del obj["bbox"]

        for v in obj.values():
            remove_bbox(v)

    elif isinstance(obj, list):
        for item in obj:
            remove_bbox(item)


# ----------------------------
# PROCESS FILE
# ----------------------------
def clean_json(input_file, output_file):
    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    remove_bbox(data)

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    print(f"✓ bbox removed and saved: {output_path}")


# ----------------------------
# RUN
# ----------------------------
if __name__ == "__main__":
    input_file = r"C:\files\math_rag\app\output\volume2\merged_mapped_content_volume 2.json"
    output_file = r"C:\files\math_rag\app\output\volume2\cleaned_merged_mapped_content_volume 2.json"

    clean_json(input_file, output_file)


# if __name__ == "__main__":

#     input_file = r'C:\files\math_rag\app\files\Volume1.md'   # change this
#     output_dir = r'C:\files\math_rag\app\output'  # change this

#     clean_md_file(input_file, output_dir)


    
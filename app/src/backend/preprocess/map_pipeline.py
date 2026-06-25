import json
from pathlib import Path
import re


# ----------------------------
# CONFIG
# ----------------------------
CHUNK_SIZE = 50


# ----------------------------
# SAFE CHUNK INDEX EXTRACTOR
# ----------------------------
def get_chunk_number(path: Path):
    match = re.search(r"chunk_(\d+)", path.stem)
    return int(match.group(1)) if match else 0


# ----------------------------
# RECURSIVE PAGE FIXER
# ----------------------------
def replace_page_idx(obj, page_mapping):
    if isinstance(obj, dict):
        if "page_idx" in obj:
            old_value = obj["page_idx"]
            if old_value in page_mapping:
                obj["page_idx"] = page_mapping[old_value]

        for v in obj.values():
            replace_page_idx(v, page_mapping)

    elif isinstance(obj, list):
        for item in obj:
            replace_page_idx(item, page_mapping)


# ----------------------------
# PROCESS SINGLE FILE
# ----------------------------
def process_file(file_path: Path, start_page: int, output_dir: Path):
    page_mapping = {i: i + start_page for i in range(CHUNK_SIZE)}

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    replace_page_idx(data, page_mapping)

    output_file = output_dir / f"mapped_output_{file_path.name}"

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    print(f"✓ {file_path.name} → start_page={start_page}")

    return output_file


# ----------------------------
# MERGE FILES
# ----------------------------
def merge_json_files(folder: Path, output_file: Path):
    json_files = sorted(
        folder.glob("mapped_output_*.json"),
        key=lambda p: get_chunk_number(p)
    )

    merged = []

    print("\n--- Merging ---")
    for f in json_files:
        print(f"Reading: {f.name}")

        with open(f, "r", encoding="utf-8") as file:
            data = json.load(file)

        if isinstance(data, list):
            merged.extend(data)
        else:
            merged.append(data)

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(merged, f, indent=4, ensure_ascii=False)

    print(f"\n✓ FINAL OUTPUT: {output_file}")
    print(f"✓ Total records: {len(merged)}")


# ----------------------------
# FULL PIPELINE
# ----------------------------
def run_pipeline(input_folder: str, output_folder: str):
    input_folder = Path(input_folder)
    output_folder = Path(output_folder)
    output_folder.mkdir(parents=True, exist_ok=True)

    json_files = sorted(
        input_folder.glob("*.json"),
        key=get_chunk_number
    )

    print(f"Found {len(json_files)} files\n")

    # ⭐ IMPORTANT FIX: use enumeration (prevents page shift bugs)
    for idx, file_path in enumerate(json_files):
        start_page = idx * CHUNK_SIZE
        process_file(file_path, start_page, output_folder)

    merge_json_files(output_folder, output_folder / "merged_final.json")


# ----------------------------
# RUN
# ----------------------------
if __name__ == "__main__":
    input_folder = r"C:\files\math_rag\app\output\mapped_output"
    output_folder = r"C:\files\math_rag\app\output\mapped_output"

    run_pipeline(input_folder, output_folder)
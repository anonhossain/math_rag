import json
from pathlib import Path

# Page mapping
page_mapping = {i: i + 725 for i in range(1000)}


def replace_page_idx(obj):
    """
    Recursively replace page_idx values using page_mapping.
    """
    if isinstance(obj, dict):
        if "page_idx" in obj:
            old_value = obj["page_idx"]

            if old_value in page_mapping:
                obj["page_idx"] = page_mapping[old_value]

        for value in obj.values():
            replace_page_idx(value)

    elif isinstance(obj, list):
        for item in obj:
            replace_page_idx(item)


def process_json(input_file, output_dir):
    # Load JSON
    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Replace page_idx values
    replace_page_idx(data)

    # Create output directory
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Output filename
    filename = Path(input_file).name
    output_file = output_dir / f"mapped_{filename}"

    # Save JSON
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    print(f"✓ Saved: {output_file}")


if __name__ == "__main__":
    input_file = r"C:\files\math_rag\app\output\volume2\cleaned_merged_mapped_content_volume 2.json"
    output_dir = r"C:\files\math_rag\app\output\volume2"

    process_json(input_file, output_dir)
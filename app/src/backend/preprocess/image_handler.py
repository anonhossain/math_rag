import json
from pathlib import Path


def fix_image_paths(data):
    """
    Recursively update img_path for type == image
    """
    if isinstance(data, dict):
        if data.get("type") == "image" and "img_path" in data:
            original_path = data["img_path"]

            # Extract only filename
            filename = Path(original_path).name

            # Update path
            data["img_path"] = f"v1images/{filename}"

        for value in data.values():
            fix_image_paths(value)

    elif isinstance(data, list):
        for item in data:
            fix_image_paths(item)


def process_json(input_file, output_file):
    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    fix_image_paths(data)

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    print(f"✓ Saved updated JSON to: {output_path}")


if __name__ == "__main__":
    input_file = r"C:\files\math_rag\app\output\volume1\volume1_final_metadata.json"
    output_file = r"C:\files\math_rag\app\output\volume1\volume1_final_metadata_fixed_images.json"

    process_json(input_file, output_file)
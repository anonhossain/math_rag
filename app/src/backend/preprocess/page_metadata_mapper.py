import json
from pathlib import Path


def build_page_metadata(content_data):
    """
    Creates:
    {
        13: {"chapter": "Sets 1", "topic": "Defining a Set"},
        14: {"chapter": "Sets 1", "topic": "Element—Number of Elements in a Set"},
        ...
    }
    """

    page_map = {}

    entries = []

    for chapter in content_data:
        chapter_name = chapter["chapter"]

        # chapter start marker
        entries.append({
            "page": chapter["page"],
            "chapter": chapter_name,
            "topic": None
        })

        # topic markers
        for topic in chapter.get("topics", []):
            entries.append({
                "page": topic["page"],
                "chapter": chapter_name,
                "topic": topic["topic"]
            })

    entries.sort(key=lambda x: x["page"])

    for i in range(len(entries)):
        current = entries[i]

        start_page = current["page"]

        if i < len(entries) - 1:
            end_page = entries[i + 1]["page"] - 1
        else:
            end_page = 9999

        for page in range(start_page, end_page + 1):
            page_map[page] = {
                "chapter": current["chapter"],
                "topic": current["topic"]
            }

    return page_map


def enrich_main_json(main_data, page_map):

    for item in main_data:

        page = item.get("page_idx")

        if page in page_map:
            item["metadata"] = page_map[page]
        else:
            item["metadata"] = {
                "chapter": None,
                "topic": None
            }

    return main_data


def merge_metadata(
        main_json_path,
        content_json_path,
        output_json_path
):

    with open(main_json_path, "r", encoding="utf-8") as f:
        main_data = json.load(f)

    with open(content_json_path, "r", encoding="utf-8") as f:
        content_data = json.load(f)

    page_map = build_page_metadata(content_data)

    final_data = enrich_main_json(main_data, page_map)

    with open(output_json_path, "w", encoding="utf-8") as f:
        json.dump(
            final_data,
            f,
            indent=4,
            ensure_ascii=False
        )

    print(f"✓ Saved: {output_json_path}")


if __name__ == "__main__":

    main_json = r"C:\files\math_rag\app\output\volume2\cleaned_merged_mapped_content_volume 2.json"

    content_json = r"C:\files\math_rag\app\output\volume2\content_offset.json"

    output_json = r"C:\files\math_rag\app\output\volume2\volume2_final_metadata.json"

    merge_metadata(
        main_json,
        content_json,
        output_json
    )
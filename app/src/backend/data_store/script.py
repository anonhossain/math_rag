import json
import psycopg2
from psycopg2.extras import Json

# ==========================================
# DATABASE CONFIG
# ==========================================

DB_CONFIG = {
    "host": "localhost",
    "database": "math_rag",
    "user": "postgres",
    "password": "123",
    "port": "5432"
}

BOOK_ID = 1
TOC_ID = 1

# ==========================================
# CONNECT
# ==========================================

conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()

# ==========================================
# LOAD TOC JSON
# ==========================================

with open("C:\\files\\math_rag\\app\\output\\volume1\\content_offset.json", "r", encoding="utf-8") as f:
    toc_data = json.load(f)

# ==========================================
# INSERT CHAPTERS + TOPICS
# ==========================================

topic_ranges = []

for chapter_obj in toc_data:

    chapter_name = chapter_obj["chapter"]
    chapter_page = chapter_obj["page"]

    cur.execute("""
        INSERT INTO chapters (
            toc_id,
            chapter_name,
            chapter_page
        )
        VALUES (%s,%s,%s)
        RETURNING chapter_id
    """, (
        TOC_ID,
        chapter_name,
        chapter_page
    ))

    chapter_id = cur.fetchone()[0]

    topics = chapter_obj.get("topics", [])

    for i, topic in enumerate(topics):

        topic_name = topic["topic"]
        topic_page = topic["page"]

        cur.execute("""
            INSERT INTO topics (
                chapter_id,
                topic_name,
                topic_page
            )
            VALUES (%s,%s,%s)
            RETURNING topic_id
        """, (
            chapter_id,
            topic_name,
            topic_page
        ))

        topic_id = cur.fetchone()[0]

        # Determine page range
        if i < len(topics) - 1:
            end_page = topics[i + 1]["page"] - 1
        else:
            end_page = 999999

        topic_ranges.append({
            "chapter_id": chapter_id,
            "topic_id": topic_id,
            "start_page": topic_page,
            "end_page": end_page
        })

conn.commit()

print(f"Inserted {len(topic_ranges)} topics")

# ==========================================
# LOAD CONTENT JSON
# ==========================================

with open(
    "C:\\files\\math_rag\\app\\output\\volume1\\volume1_final_metadata_fixed_images.json",
    "r",
    encoding="utf-8"
) as f:
    content_data = json.load(f)

# ==========================================
# HELPER
# ==========================================

def find_topic(page_idx):

    for t in topic_ranges:

        if t["start_page"] <= page_idx <= t["end_page"]:
            return (
                t["chapter_id"],
                t["topic_id"]
            )

    return None, None

# ==========================================
# INSERT CONTENT
# ==========================================

inserted = 0

for item in content_data:

    page_idx = item.get("page_idx")

    chapter_id, topic_id = find_topic(page_idx)

    content_type = item.get("type")

    text_content = item.get("text")

    image_path = item.get("img_path")

    metadata = item.get("metadata", {})

    cur.execute("""
        INSERT INTO content_blocks (
            book_id,
            page_idx,
            content_type,
            text_content,
            image_path,
            chapter_id,
            topic_id,
            metadata
        )
        VALUES (
            %s,%s,%s,%s,%s,%s,%s,%s
        )
    """, (
        BOOK_ID,
        page_idx,
        content_type,
        text_content,
        image_path,
        chapter_id,
        topic_id,
        Json(metadata)
    ))

    inserted += 1

conn.commit()

print(f"Inserted {inserted} content blocks")

# ==========================================
# DONE
# ==========================================

cur.close()
conn.close()

print("Import complete.")
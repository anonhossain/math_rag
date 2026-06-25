import json
import psycopg2
from psycopg2 import sql
import os


# -----------------------------
# DB CONFIG
# -----------------------------
DB_HOST = "localhost"
DB_USER = "postgres"
DB_PASSWORD = "123"
DB_PORT = "5432"


# -----------------------------
# CONNECT TO POSTGRES
# -----------------------------
def connect_db(db_name=None):
    conn = psycopg2.connect(
        dbname=db_name if db_name else "postgres",
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )
    conn.autocommit = True
    return conn


# -----------------------------
# CREATE DATABASE IF NOT EXISTS
# -----------------------------
def create_database(db_name):
    conn = connect_db()
    cur = conn.cursor()

    cur.execute(f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'")
    exists = cur.fetchone()

    if not exists:
        cur.execute(sql.SQL("CREATE DATABASE {}").format(
            sql.Identifier(db_name)
        ))
        print(f"✓ Database '{db_name}' created")
    else:
        print(f"✓ Database '{db_name}' already exists")

    cur.close()
    conn.close()


# -----------------------------
# CREATE TABLES
# -----------------------------
def create_tables(conn):
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS table_of_content (
            id SERIAL PRIMARY KEY,
            chapter TEXT,
            page INT,
            topics JSONB
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS book_data (
            id SERIAL PRIMARY KEY,
            type TEXT,
            text TEXT,
            img_path TEXT,
            page_idx INT,
            chapter TEXT,
            topic TEXT
        );
    """)

    conn.commit()
    cur.close()
    print("✓ Tables created")


# -----------------------------
# INSERT CONTENT OFFSET
# -----------------------------
def insert_toc(conn, toc_data):
    cur = conn.cursor()

    for item in toc_data:
        cur.execute("""
            INSERT INTO table_of_content (chapter, page, topics)
            VALUES (%s, %s, %s)
        """, (
            item.get("chapter"),
            item.get("page"),
            json.dumps(item.get("topics", []))
        ))

    conn.commit()
    cur.close()
    print("✓ TOC inserted")


# -----------------------------
# INSERT BOOK DATA
# -----------------------------
def insert_book_data(conn, book_data):
    cur = conn.cursor()

    for item in book_data:
        cur.execute("""
            INSERT INTO book_data (type, text, img_path, page_idx, chapter, topic)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            item.get("type"),
            item.get("text"),
            item.get("img_path"),
            item.get("page_idx"),
            item.get("metadata", {}).get("chapter"),
            item.get("metadata", {}).get("topic")
        ))

    conn.commit()
    cur.close()
    print("✓ Book data inserted")


# -----------------------------
# MAIN PIPELINE
# -----------------------------
def run_pipeline(
    db_name,
    book_name,
    toc_json_path,
    book_json_path
):

    # Step 1: Create DB
    create_database(db_name)

    # Step 2: Connect to DB
    conn = connect_db(db_name)

    # Step 3: Create tables
    create_tables(conn)

    # Step 4: Load JSON files
    with open(toc_json_path, "r", encoding="utf-8") as f:
        toc_data = json.load(f)

    with open(book_json_path, "r", encoding="utf-8") as f:
        book_data = json.load(f)

    # Step 5: Insert data
    insert_toc(conn, toc_data)
    insert_book_data(conn, book_data)

    conn.close()

    print(f"\n🚀 Pipeline completed for book: {book_name}")


# -----------------------------
# ENTRY POINT
# -----------------------------
if __name__ == "__main__":

    db_name = "math_rag"
    book_name = "Volume 1"
    toc_json = r"C:\files\math_rag\app\output\volume1\content_offset.json"
    book_json = r"C:\files\math_rag\app\output\volume1\volume1_final_metadata_fixed_images.json"

    run_pipeline(
        db_name,
        book_name,
        toc_json,
        book_json
    )
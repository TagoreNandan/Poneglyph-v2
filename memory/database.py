import os
import sqlite3
from pathlib import Path

# Where the SQLite file lives. On Railway, attach a volume to the service and
# reports persist across deploys automatically (Railway sets
# RAILWAY_VOLUME_MOUNT_PATH). DB_PATH overrides both.
_volume = os.getenv("RAILWAY_VOLUME_MOUNT_PATH")
DB_NAME = os.getenv("DB_PATH") or (os.path.join(_volume, "research.db") if _volume else "memory/research.db")


import json

SEED_FILE = Path(__file__).resolve().parent.parent / "data" / "seed_reports.json"


def seed_archive_reports(conn):
    """Load the archived showcase reports on an empty database.

    data/seed_reports.json holds real reports generated earlier by the
    pipeline. Hosts with ephemeral disks start from an empty database on every
    deploy, so this keeps the public archive populated.
    """
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM research_history")
    if cursor.fetchone()[0] > 0 or not SEED_FILE.exists():
        return

    seeds = json.loads(SEED_FILE.read_text(encoding="utf-8"))
    # Insert oldest-listed last so the first seed (the featured report) gets the
    # highest id and shows first in history.
    for r_data in reversed(seeds):
        cursor.execute(
            """
            INSERT INTO research_history
            (query, route, report, timestamp, sources, insights, hero_image, domain)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                r_data["query"],
                r_data["route"],
                r_data["report"],
                r_data.get("timestamp"),
                json.dumps(r_data.get("sources") or []),
                json.dumps(r_data.get("insights") or {}),
                r_data.get("hero_image"),
                r_data.get("domain")
            )
        )
    print(f"Seeded {len(seeds)} archived reports from {SEED_FILE.name}")


def init_db():

    conn = sqlite3.connect(
        DB_NAME
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS research_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT,
            route TEXT,
            report TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    
    # Run column migrations
    cursor.execute("PRAGMA table_info(research_history)")
    columns = [col[1] for col in cursor.fetchall()]
    if "sources" not in columns:
        cursor.execute("ALTER TABLE research_history ADD COLUMN sources TEXT")
    if "insights" not in columns:
        cursor.execute("ALTER TABLE research_history ADD COLUMN insights TEXT")
    if "hero_image" not in columns:
        cursor.execute("ALTER TABLE research_history ADD COLUMN hero_image TEXT")
    if "domain" not in columns:
        cursor.execute("ALTER TABLE research_history ADD COLUMN domain TEXT")

    seed_archive_reports(conn)

    conn.commit()
    conn.close()

def save_research(
    query,
    route,
    report,
    sources=None,
    insights=None,
    hero_image=None,
    domain=None
):

    conn = sqlite3.connect(
        DB_NAME
    )

    cursor = conn.cursor()

    sources_json = json.dumps(sources or [])
    
    if not domain:
        if insights and isinstance(insights, dict) and "domain" in insights:
            domain = insights["domain"]
    if not domain:
        from agents.research_agent import classify_research_domain
        domain = classify_research_domain(query)

    if insights and isinstance(insights, dict):
        insights["domain"] = domain
        insights_json = json.dumps(insights)
    else:
        insights_json = json.dumps({"domain": domain})

    # Requirement 6: Verify image URLs are persisted before report save.
    if not hero_image:
        if insights and isinstance(insights, dict) and "hero_image" in insights:
            hero_image = insights["hero_image"]
    if not hero_image and report:
        import re
        img_urls = re.findall(r'!\[.*?\]\(((?:[^()]+|\([^()]*\))*)\)', report)
        if img_urls:
            hero_image = img_urls[0]

    # Requirement 1: Log SAVED_HERO
    print(f"SAVED_HERO: {hero_image}")

    cursor.execute(
        """
        INSERT INTO research_history
        (
            query,
            route,
            report,
            sources,
            insights,
            hero_image,
            domain
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            query,
            route,
            report,
            sources_json,
            insights_json,
            hero_image,
            domain
        )
    )

    conn.commit()
    conn.close()


def get_history():

    conn = sqlite3.connect(
        DB_NAME
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            query,
            route,
            timestamp,
            domain
        FROM research_history
        WHERE report NOT LIKE '%temporarily unavailable%'
          AND report NOT LIKE '%no report was generated%'
          AND report NOT LIKE '%Research generation could not be completed%'
        ORDER BY id DESC
        """
    )

    rows = cursor.fetchall()

    conn.close()

    return rows


def get_report_by_id(report_id):

    conn = sqlite3.connect(
        DB_NAME
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            query,
            route,
            report,
            timestamp,
            sources,
            insights,
            hero_image,
            domain
        FROM research_history
        WHERE id = ?
        """,
        (report_id,)
    )

    row = cursor.fetchone()

    conn.close()

    return row

def get_latest_report():

    conn = sqlite3.connect(
        DB_NAME
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            query,
            route,
            report,
            timestamp
        FROM research_history
        ORDER BY id DESC
        LIMIT 1
        """
    )

    row = cursor.fetchone()

    conn.close()

    return row

def delete_report_by_id(report_id):
    conn = sqlite3.connect(
        DB_NAME
    )
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM research_history WHERE id = ?",
        (report_id,)
    )
    conn.commit()
    conn.close()
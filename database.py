import os
import sqlite3

# Database path (RapidRoute/backend/ambulance.db)
DB_PATH = os.path.join(os.path.dirname(__file__), "ambulance.db")


def get_connection():
    """Create and return a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the dispatches table if it doesn't exist."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dispatches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            origin TEXT NOT NULL,
            destination TEXT NOT NULL,
            origin_source TEXT,
            standard_time REAL,
            optimized_time REAL,
            time_saved REAL,
            congestion_level TEXT,
            standard_distance REAL,
            optimized_distance REAL
        )
    """)

    conn.commit()
    conn.close()


def save_dispatch(
    origin,
    dest,
    origin_source,
    standard_time,
    optimized_time,
    time_saved,
    congestion_level,
    std_dist,
    opt_dist
):
    """Save a new ambulance dispatch."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO dispatches (
            origin,
            destination,
            origin_source,
            standard_time,
            optimized_time,
            time_saved,
            congestion_level,
            standard_distance,
            optimized_distance
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        origin,
        dest,
        origin_source,
        standard_time,
        optimized_time,
        time_saved,
        congestion_level,
        std_dist,
        opt_dist
    ))

    conn.commit()
    conn.close()


def get_all_dispatches():
    """Return all dispatch records as a list of dictionaries."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM dispatches
        ORDER BY timestamp DESC
    """)

    rows = cursor.fetchall()

    conn.close()

    return [dict(row) for row in rows]


def get_summary_stats():
    """Return dashboard summary statistics."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COUNT(*),
            AVG(time_saved),
            SUM(time_saved)
        FROM dispatches
    """)

    total, avg_saved, total_saved = cursor.fetchone()

    cursor.execute("""
        SELECT congestion_level
        FROM dispatches
        GROUP BY congestion_level
        ORDER BY COUNT(*) DESC
        LIMIT 1
    """)

    row = cursor.fetchone()
    avg_congestion = row[0] if row else "N/A"

    conn.close()

    return {
        "total_dispatches": total or 0,
        "avg_time_saved": round(avg_saved, 2) if avg_saved else 0,
        "total_time_saved": round(total_saved, 2) if total_saved else 0,
        "avg_congestion_level": avg_congestion
    }


# Create the database and table automatically when imported
init_db()


if __name__ == "__main__":
    print("Database initialized successfully.")
    print(get_summary_stats())
#!/usr/bin/env python3
"""
Script to update created_at dates for partition testing.
Distributes 2M records across 4 years:
- First 500k: 2022
- Second 500k: 2023
- Third 500k: 2024
- Last 500k: 2025
"""

import psycopg2
from datetime import datetime

# Database connection parameters
DB_PARAMS = {
    'dbname': 'your_database_name',  # Update this
    'user': 'your_username',          # Update this
    'password': 'your_password',      # Update this (if needed)
    'host': 'localhost',
    'port': '5432'
}

def update_created_at_dates():
    """Update created_at dates for books in batches"""

    try:
        # Connect to database
        conn = psycopg2.connect(**DB_PARAMS)
        cur = conn.cursor()

        # First, get the total count and ID range
        cur.execute("SELECT COUNT(*) as total, MIN(id) as min_id, MAX(id) as max_id FROM books_book")
        result = cur.fetchone()
        total, min_id, max_id = result

        print(f"Total records: {total}")
        print(f"ID range: {min_id} to {max_id}")

        # Calculate quartiles based on ordered IDs
        cur.execute("""
            SELECT
                MIN(id) as min_id,
                MAX(id) as max_id,
                COUNT(*) as count
            FROM books_book
        """)
        result = cur.fetchone()

        # Get the IDs at each quartile boundary
        cur.execute("""
            WITH ordered_books AS (
                SELECT id, ROW_NUMBER() OVER (ORDER BY id) as row_num
                FROM books_book
            )
            SELECT
                MAX(CASE WHEN row_num <= (SELECT COUNT(*) FROM books_book) * 0.25 THEN id END) as q1_max,
                MAX(CASE WHEN row_num <= (SELECT COUNT(*) FROM books_book) * 0.50 THEN id END) as q2_max,
                MAX(CASE WHEN row_num <= (SELECT COUNT(*) FROM books_book) * 0.75 THEN id END) as q3_max,
                MAX(id) as q4_max
            FROM ordered_books
        """)
        boundaries = cur.fetchone()
        q1_max, q2_max, q3_max, q4_max = boundaries

        print(f"\nQuartile boundaries:")
        print(f"Q1 (2022): IDs up to {q1_max}")
        print(f"Q2 (2023): IDs {q1_max + 1} to {q2_max}")
        print(f"Q3 (2024): IDs {q2_max + 1} to {q3_max}")
        print(f"Q4 (2025): IDs {q3_max + 1} to {q4_max}")

        # Update records for 2022 (First quartile)
        print(f"\nUpdating Q1 records to 2022...")
        cur.execute("""
            UPDATE books_book
            SET created_at = '2022-06-15 10:00:00'::timestamp + (random() * interval '365 days')
            WHERE id <= %s
        """, (q1_max,))
        print(f"Updated {cur.rowcount} records to 2022")

        # Update records for 2023 (Second quartile)
        print(f"Updating Q2 records to 2023...")
        cur.execute("""
            UPDATE books_book
            SET created_at = '2023-01-01 00:00:00'::timestamp + (random() * interval '365 days')
            WHERE id > %s AND id <= %s
        """, (q1_max, q2_max))
        print(f"Updated {cur.rowcount} records to 2023")

        # Update records for 2024 (Third quartile)
        print(f"Updating Q3 records to 2024...")
        cur.execute("""
            UPDATE books_book
            SET created_at = '2024-01-01 00:00:00'::timestamp + (random() * interval '366 days')
            WHERE id > %s AND id <= %s
        """, (q2_max, q3_max))
        print(f"Updated {cur.rowcount} records to 2024")

        # Update records for 2025 (Fourth quartile)
        print(f"Updating Q4 records to 2025...")
        cur.execute("""
            UPDATE books_book
            SET created_at = '2025-01-01 00:00:00'::timestamp + (random() * interval '365 days')
            WHERE id > %s
        """, (q3_max,))
        print(f"Updated {cur.rowcount} records to 2025")

        # Commit the changes
        conn.commit()

        # Verify the distribution
        print("\n=== Verification ===")
        cur.execute("""
            SELECT
                EXTRACT(YEAR FROM created_at) as year,
                COUNT(*) as count
            FROM books_book
            GROUP BY EXTRACT(YEAR FROM created_at)
            ORDER BY year
        """)

        print("\nRecords per year:")
        for row in cur.fetchall():
            print(f"  {int(row[0])}: {row[1]:,} records")

        cur.close()
        conn.close()

        print("\n✓ Update completed successfully!")

    except Exception as e:
        print(f"Error: {e}")
        if conn:
            conn.rollback()
        raise

if __name__ == "__main__":
    print("=" * 60)
    print("Updating created_at dates for partition testing")
    print("=" * 60)

    # Ask for confirmation
    response = input("\nThis will update ~2M records. Continue? (yes/no): ")
    if response.lower() != 'yes':
        print("Aborted.")
        exit(0)

    update_created_at_dates()

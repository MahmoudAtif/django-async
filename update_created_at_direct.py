#!/usr/bin/env python3
"""
Direct SQL script to update created_at dates for partition testing.
Distributes 2M records across 4 years: 2022, 2023, 2024, 2025
Each year gets approximately 500k records.
"""

import psycopg
from datetime import datetime

# Database connection parameters from Django settings
DB_PARAMS = {
    'dbname': 'django_async_db',
    'user': 'hms',
    'password': 'hms',
    'host': 'localhost',
    'port': '5432'
}

def update_created_at_dates():
    """Update created_at dates for books in batches by year"""

    conn = None
    try:
        # Connect to database
        print("Connecting to database...")
        conn = psycopg.connect(**DB_PARAMS)
        conn.autocommit = False  # We want to control transactions
        cur = conn.cursor()

        # Get the total count and ID range
        print("\n=== Analyzing current data ===")
        cur.execute("SELECT COUNT(*) as total, MIN(id) as min_id, MAX(id) as max_id FROM books_book")
        result = cur.fetchone()
        total, min_id, max_id = result

        print(f"Total records: {total:,}")
        print(f"ID range: {min_id:,} to {max_id:,}")

        # Calculate quartile boundaries (500k records each)
        records_per_year = total // 4
        print(f"Records per year (target): {records_per_year:,}")

        # Get the ID at each boundary using NTILE or row numbers
        print("\nCalculating quartile boundaries...")
        cur.execute("""
            WITH ranked AS (
                SELECT
                    id,
                    NTILE(4) OVER (ORDER BY id) as quartile
                FROM books_book
            )
            SELECT
                MAX(CASE WHEN quartile = 1 THEN id END) as q1_max,
                MAX(CASE WHEN quartile = 2 THEN id END) as q2_max,
                MAX(CASE WHEN quartile = 3 THEN id END) as q3_max,
                MAX(CASE WHEN quartile = 4 THEN id END) as q4_max
            FROM ranked
        """)
        boundaries = cur.fetchone()
        q1_max, q2_max, q3_max, q4_max = boundaries

        print(f"\nQuartile ID boundaries:")
        print(f"  2022 (Q1): IDs {min_id:,} to {q1_max:,}")
        print(f"  2023 (Q2): IDs {q1_max + 1:,} to {q2_max:,}")
        print(f"  2024 (Q3): IDs {q2_max + 1:,} to {q3_max:,}")
        print(f"  2025 (Q4): IDs {q3_max + 1:,} to {q4_max:,}")

        print("\n=== Starting updates ===")

        # Update Q1 records to 2022
        print("\n[1/4] Updating records to 2022...")
        cur.execute("""
            UPDATE books_book
            SET created_at = '2022-01-01 00:00:00'::timestamp + (random() * interval '365 days')
            WHERE id <= %s
        """, (q1_max,))
        count_2022 = cur.rowcount
        print(f"  ✓ Updated {count_2022:,} records to 2022")

        # Update Q2 records to 2023
        print("\n[2/4] Updating records to 2023...")
        cur.execute("""
            UPDATE books_book
            SET created_at = '2023-01-01 00:00:00'::timestamp + (random() * interval '365 days')
            WHERE id > %s AND id <= %s
        """, (q1_max, q2_max))
        count_2023 = cur.rowcount
        print(f"  ✓ Updated {count_2023:,} records to 2023")

        # Update Q3 records to 2024
        print("\n[3/4] Updating records to 2024...")
        cur.execute("""
            UPDATE books_book
            SET created_at = '2024-01-01 00:00:00'::timestamp + (random() * interval '366 days')
            WHERE id > %s AND id <= %s
        """, (q2_max, q3_max))
        count_2024 = cur.rowcount
        print(f"  ✓ Updated {count_2024:,} records to 2024")

        # Update Q4 records to 2025
        print("\n[4/4] Updating records to 2025...")
        cur.execute("""
            UPDATE books_book
            SET created_at = '2025-01-01 00:00:00'::timestamp + (random() * interval '365 days')
            WHERE id > %s
        """, (q3_max,))
        count_2025 = cur.rowcount
        print(f"  ✓ Updated {count_2025:,} records to 2025")

        # Commit all changes
        print("\nCommitting changes...")
        conn.commit()

        # Verify the distribution
        print("\n=== Verification ===")
        cur.execute("""
            SELECT
                EXTRACT(YEAR FROM created_at) as year,
                COUNT(*) as count,
                MIN(created_at) as earliest,
                MAX(created_at) as latest
            FROM books_book
            GROUP BY EXTRACT(YEAR FROM created_at)
            ORDER BY year
        """)

        print("\nFinal distribution:")
        print(f"{'Year':<10} {'Records':<15} {'Date Range'}")
        print("-" * 70)
        for row in cur.fetchall():
            year = int(row[0])
            count = row[1]
            earliest = row[2].strftime('%Y-%m-%d')
            latest = row[3].strftime('%Y-%m-%d')
            print(f"{year:<10} {count:>10,}      {earliest} to {latest}")

        total_updated = count_2022 + count_2023 + count_2024 + count_2025
        print(f"\n{'Total':<10} {total_updated:>10,}")

        cur.close()
        conn.close()

        print("\n✓ Update completed successfully!")
        print("\nYou can now create partitions based on created_at year.")

    except Exception as e:
        print(f"\n✗ Error: {e}")
        if conn:
            print("Rolling back changes...")
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    print("=" * 70)
    print("UPDATING CREATED_AT DATES FOR PARTITION TESTING")
    print("=" * 70)
    print("\nThis will update ~2M records with dates distributed across:")
    print("  • 2022: ~500k records")
    print("  • 2023: ~500k records")
    print("  • 2024: ~500k records")
    print("  • 2025: ~500k records")

    # Ask for confirmation
    response = input("\nContinue? (yes/no): ")
    if response.lower() != 'yes':
        print("\nAborted.")
        exit(0)

    print()
    update_created_at_dates()

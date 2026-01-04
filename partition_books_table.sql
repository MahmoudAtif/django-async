-- ============================================================================
-- SQL Script to Partition books_book Table by Year (created_at)
-- ============================================================================
-- This script will:
-- 1. Rename the existing books_book table
-- 2. Create a new partitioned books_book table
-- 3. Create partitions for each year (2022, 2023, 2024, 2025)
-- 4. Migrate data from old table to partitioned table
-- 5. Recreate indexes and constraints
-- ============================================================================

BEGIN;

-- Step 1: Rename the existing table
-- ============================================================================
ALTER TABLE books_book RENAME TO books_book_old;

-- Step 2: Create the new partitioned table
-- ============================================================================
CREATE TABLE books_book (
    id BIGINT NOT NULL,
    title VARCHAR(200) NOT NULL,
    author VARCHAR(100) NOT NULL,
    published_date DATE NOT NULL,
    isbn VARCHAR(13) NOT NULL,
    price NUMERIC(6, 2) NOT NULL,
    category VARCHAR(50) NOT NULL,
    is_available BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL,
    PRIMARY KEY (id, created_at)  -- Partition key must be part of primary key
) PARTITION BY RANGE (created_at);

-- Step 3: Create partitions for each year
-- ============================================================================

-- Partition for 2022
CREATE TABLE books_book_2022 PARTITION OF books_book
    FOR VALUES FROM ('2022-01-01') TO ('2023-01-01');

-- Partition for 2023
CREATE TABLE books_book_2023 PARTITION OF books_book
    FOR VALUES FROM ('2023-01-01') TO ('2024-01-01');

-- Partition for 2024
CREATE TABLE books_book_2024 PARTITION OF books_book
    FOR VALUES FROM ('2024-01-01') TO ('2025-01-01');

-- Partition for 2025
CREATE TABLE books_book_2025 PARTITION OF books_book
    FOR VALUES FROM ('2025-01-01') TO ('2026-01-01');

-- Optional: Create a default partition for any dates outside the specified ranges
CREATE TABLE books_book_default PARTITION OF books_book DEFAULT;

-- Step 4: Migrate data from old table to new partitioned table
-- ============================================================================
INSERT INTO books_book
SELECT * FROM books_book_old;

-- Step 5: Recreate indexes
-- ============================================================================

-- Recreate the price index (will be created on each partition automatically)
CREATE INDEX books_book_price_idx ON books_book (price);

-- Create index on ISBN for uniqueness checks
CREATE UNIQUE INDEX books_book_isbn_idx ON books_book (isbn, created_at);

-- Optional: Create indexes on created_at for better partition pruning
CREATE INDEX books_book_2022_created_at_idx ON books_book_2022 (created_at);
CREATE INDEX books_book_2023_created_at_idx ON books_book_2023 (created_at);
CREATE INDEX books_book_2024_created_at_idx ON books_book_2024 (created_at);
CREATE INDEX books_book_2025_created_at_idx ON books_book_2025 (created_at);

-- Step 6: Create sequence for id (if it doesn't exist)
-- ============================================================================
-- Get the current max ID and create/reset sequence
DO $$
DECLARE
    max_id BIGINT;
BEGIN
    SELECT COALESCE(MAX(id), 0) + 1 INTO max_id FROM books_book;

    -- Try to create sequence, if it exists, just set the value
    BEGIN
        CREATE SEQUENCE books_book_id_seq;
        EXCEPTION WHEN duplicate_table THEN
            -- Sequence already exists, do nothing
    END;

    -- Set the sequence value
    PERFORM setval('books_book_id_seq', max_id, false);

    -- Set the sequence as default for the id column
    ALTER TABLE books_book ALTER COLUMN id SET DEFAULT nextval('books_book_id_seq');
END $$;

-- Step 7: Verify the partitioning
-- ============================================================================
-- Check partition information
SELECT
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE tablename LIKE 'books_book%'
ORDER BY tablename;

-- Verify record distribution across partitions
SELECT
    'books_book_2022' as partition,
    COUNT(*) as record_count
FROM books_book_2022
UNION ALL
SELECT
    'books_book_2023' as partition,
    COUNT(*) as record_count
FROM books_book_2023
UNION ALL
SELECT
    'books_book_2024' as partition,
    COUNT(*) as record_count
FROM books_book_2024
UNION ALL
SELECT
    'books_book_2025' as partition,
    COUNT(*) as record_count
FROM books_book_2025
UNION ALL
SELECT
    'books_book_default' as partition,
    COUNT(*) as record_count
FROM books_book_default
UNION ALL
SELECT
    'TOTAL' as partition,
    COUNT(*) as record_count
FROM books_book;

COMMIT;

-- ============================================================================
-- OPTIONAL: After verifying everything works, drop the old table
-- ============================================================================
-- Uncomment the following line after you've verified the partitioning works correctly:
-- DROP TABLE books_book_old;

-- ============================================================================
-- Query to test partition pruning
-- ============================================================================
-- Run this query and use EXPLAIN ANALYZE to see which partitions are scanned
-- EXPLAIN ANALYZE
-- SELECT * FROM books_book
-- WHERE created_at >= '2023-01-01' AND created_at < '2024-01-01'
-- AND price BETWEEN 10 AND 100;

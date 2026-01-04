-- ============================================================================
-- Complete Partitioning Solution with Automatic Partition Creation
-- ============================================================================
-- This script:
-- 1. Creates a new partitioned books_book table
-- 2. Creates initial partitions for 2022-2025
-- 3. Migrates data from the old table
-- 4. Sets up automatic partition creation trigger for future years
-- ============================================================================

BEGIN;

-- Step 1: Rename existing table
-- ============================================================================
ALTER TABLE books_book RENAME TO books_book_old;

-- Step 2: Create new partitioned table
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
    PRIMARY KEY (id, created_at)
) PARTITION BY RANGE (created_at);

-- Step 3: Create automatic partition creation function
-- ============================================================================
CREATE OR REPLACE FUNCTION create_partition_if_not_exists()
RETURNS TRIGGER AS $$
DECLARE
    partition_year INT;
    partition_name TEXT;
    start_date DATE;
    end_date DATE;
BEGIN
    -- Extract the year from created_at
    partition_year := EXTRACT(YEAR FROM NEW.created_at);

    -- Generate partition name
    partition_name := 'books_book_' || partition_year;

    -- Calculate date range for the partition
    start_date := DATE(partition_year || '-01-01');
    end_date := DATE((partition_year + 1) || '-01-01');

    -- Check if partition exists, if not create it
    IF NOT EXISTS (
        SELECT 1
        FROM pg_class c
        JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE c.relname = partition_name
        AND n.nspname = 'public'
    ) THEN
        -- Create the partition
        EXECUTE format(
            'CREATE TABLE IF NOT EXISTS %I PARTITION OF books_book FOR VALUES FROM (%L) TO (%L)',
            partition_name,
            start_date,
            end_date
        );

        -- Create index on created_at for the new partition
        EXECUTE format(
            'CREATE INDEX IF NOT EXISTS %I ON %I (created_at)',
            partition_name || '_created_at_idx',
            partition_name
        );

        -- Log partition creation
        RAISE NOTICE 'Auto-created partition % for date range % to %',
            partition_name, start_date, end_date;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Step 4: Create trigger
-- ============================================================================
CREATE TRIGGER trigger_create_partition_before_insert
    BEFORE INSERT ON books_book
    FOR EACH ROW
    EXECUTE FUNCTION create_partition_if_not_exists();

-- Step 5: Create initial partitions for existing data (2022-2025)
-- ============================================================================
CREATE TABLE books_book_2022 PARTITION OF books_book
    FOR VALUES FROM ('2022-01-01') TO ('2023-01-01');

-- CREATE TABLE books_book_2023 PARTITION OF books_book
--     FOR VALUES FROM ('2023-01-01') TO ('2024-01-01');

-- CREATE TABLE books_book_2024 PARTITION OF books_book
--     FOR VALUES FROM ('2024-01-01') TO ('2025-01-01');

-- CREATE TABLE books_book_2025 PARTITION OF books_book
--     FOR VALUES FROM ('2025-01-01') TO ('2026-01-01');

-- Optional: Create default partition for any outlier dates
-- CREATE TABLE books_book_default PARTITION OF books_book DEFAULT;

-- Step 6: Migrate data (disable trigger for bulk insert performance)
-- ============================================================================
ALTER TABLE books_book DISABLE TRIGGER trigger_create_partition_before_insert;

INSERT INTO books_book
SELECT * FROM books_book_old;

ALTER TABLE books_book ENABLE TRIGGER trigger_create_partition_before_insert;

-- Step 7: Recreate indexes
-- ============================================================================
-- Price index (inherited by all partitions)
CREATE INDEX books_book_price_idx ON books_book (price);

-- ISBN unique index (must include partition key)
CREATE UNIQUE INDEX books_book_isbn_created_at_idx ON books_book (isbn, created_at);

-- Created_at indexes on each existing partition
CREATE INDEX books_book_2022_created_at_idx ON books_book_2022 (created_at);
CREATE INDEX books_book_2023_created_at_idx ON books_book_2023 (created_at);
CREATE INDEX books_book_2024_created_at_idx ON books_book_2024 (created_at);
CREATE INDEX books_book_2025_created_at_idx ON books_book_2025 (created_at);

-- Step 8: Setup sequence for auto-increment
-- ============================================================================
DO $$
DECLARE
    max_id BIGINT;
BEGIN
    SELECT COALESCE(MAX(id), 0) + 1 INTO max_id FROM books_book;

    BEGIN
        CREATE SEQUENCE books_book_id_seq;
    EXCEPTION WHEN duplicate_table THEN
        NULL;
    END;

    PERFORM setval('books_book_id_seq', max_id, false);
    ALTER TABLE books_book ALTER COLUMN id SET DEFAULT nextval('books_book_id_seq');
END $$;

-- Step 9: Helper functions
-- ============================================================================

-- Function to manually create partition for a specific year
CREATE OR REPLACE FUNCTION create_partition_for_year(year_to_create INT)
RETURNS TEXT AS $$
DECLARE
    partition_name TEXT;
    start_date DATE;
    end_date DATE;
    result_msg TEXT;
BEGIN
    partition_name := 'books_book_' || year_to_create;
    start_date := DATE(year_to_create || '-01-01');
    end_date := DATE((year_to_create + 1) || '-01-01');

    IF EXISTS (
        SELECT 1
        FROM pg_class c
        JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE c.relname = partition_name
        AND n.nspname = 'public'
    ) THEN
        result_msg := 'Partition ' || partition_name || ' already exists';
    ELSE
        EXECUTE format(
            'CREATE TABLE %I PARTITION OF books_book FOR VALUES FROM (%L) TO (%L)',
            partition_name,
            start_date,
            end_date
        );

        EXECUTE format(
            'CREATE INDEX %I ON %I (created_at)',
            partition_name || '_created_at_idx',
            partition_name
        );

        result_msg := 'Created partition ' || partition_name || ' for ' ||
                      start_date || ' to ' || end_date;
    END IF;

    RETURN result_msg;
END;
$$ LANGUAGE plpgsql;

-- Function to list all partitions
CREATE OR REPLACE FUNCTION list_book_partitions()
RETURNS TABLE (
    partition_name TEXT,
    partition_range TEXT,
    size_pretty TEXT
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        c.relname::TEXT,
        pg_get_expr(c.relpartbound, c.oid)::TEXT,
        pg_size_pretty(pg_total_relation_size(c.oid))
    FROM pg_class c
    JOIN pg_inherits i ON i.inhrelid = c.oid
    JOIN pg_class p ON p.oid = i.inhparent
    WHERE p.relname = 'books_book'
    ORDER BY c.relname;
END;
$$ LANGUAGE plpgsql;

COMMIT;

-- ============================================================================
-- Verification
-- ============================================================================

-- View all partitions
SELECT * FROM list_book_partitions();

-- Count records per partition
SELECT
    'books_book_2022' as partition, COUNT(*) as count FROM books_book_2022
UNION ALL SELECT
    'books_book_2023', COUNT(*) FROM books_book_2023
UNION ALL SELECT
    'books_book_2024', COUNT(*) FROM books_book_2024
UNION ALL SELECT
    'books_book_2025', COUNT(*) FROM books_book_2025
UNION ALL SELECT
    'books_book_default', COUNT(*) FROM books_book_default
UNION ALL SELECT
    'TOTAL', COUNT(*) FROM books_book;

-- ============================================================================
-- After verification, drop old table
-- ============================================================================
-- DROP TABLE books_book_old;

-- ============================================================================
-- Test automatic partition creation
-- ============================================================================
-- Uncomment to test: insert a record for 2026 and watch the partition auto-create
-- INSERT INTO books_book (id, title, author, published_date, isbn, price, category, created_at, updated_at)
-- VALUES (nextval('books_book_id_seq'), 'Test 2026', 'Author', '2026-01-01', '9780000000099', 25.00, 'Test', '2026-06-15 12:00:00+00', NOW());
--
-- SELECT * FROM list_book_partitions();  -- You should see books_book_2026 now

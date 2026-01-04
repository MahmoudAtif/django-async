-- ============================================================================
-- Automatic Partition Creation using Triggers
-- ============================================================================
-- This script creates a trigger function that automatically creates
-- partitions when new data with a new year is inserted
-- ============================================================================

-- Step 1: Create function to automatically create partitions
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
        RAISE NOTICE 'Created partition % for date range % to %',
            partition_name, start_date, end_date;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Step 2: Create trigger that fires BEFORE INSERT
-- ============================================================================
CREATE TRIGGER trigger_create_partition_before_insert
    BEFORE INSERT ON books_book
    FOR EACH ROW
    EXECUTE FUNCTION create_partition_if_not_exists();

-- Step 3: Helper function to manually create partition for a specific year
-- ============================================================================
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

    -- Check if partition already exists
    IF EXISTS (
        SELECT 1
        FROM pg_class c
        JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE c.relname = partition_name
        AND n.nspname = 'public'
    ) THEN
        result_msg := 'Partition ' || partition_name || ' already exists';
    ELSE
        -- Create the partition
        EXECUTE format(
            'CREATE TABLE %I PARTITION OF books_book FOR VALUES FROM (%L) TO (%L)',
            partition_name,
            start_date,
            end_date
        );

        -- Create index on created_at
        EXECUTE format(
            'CREATE INDEX %I ON %I (created_at)',
            partition_name || '_created_at_idx',
            partition_name
        );

        result_msg := 'Created partition ' || partition_name || ' for date range ' ||
                      start_date || ' to ' || end_date;
    END IF;

    RETURN result_msg;
END;
$$ LANGUAGE plpgsql;

-- Step 4: Helper function to list all partitions
-- ============================================================================
CREATE OR REPLACE FUNCTION list_book_partitions()
RETURNS TABLE (
    partition_name TEXT,
    partition_range TEXT,
    size_pretty TEXT
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        c.relname::TEXT as partition_name,
        pg_get_expr(c.relpartbound, c.oid)::TEXT as partition_range,
        pg_size_pretty(pg_total_relation_size(c.oid)) as size_pretty
    FROM pg_class c
    JOIN pg_inherits i ON i.inhrelid = c.oid
    JOIN pg_class p ON p.oid = i.inhparent
    WHERE p.relname = 'books_book'
    ORDER BY c.relname;
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- Usage Examples:
-- ============================================================================

-- View all existing partitions:
-- SELECT * FROM list_book_partitions();

-- Manually create a partition for a specific year:
-- SELECT create_partition_for_year(2026);

-- Test automatic partition creation by inserting a record for a new year:
-- INSERT INTO books_book (...) VALUES (...);  -- with created_at in 2026

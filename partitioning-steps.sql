-- -- -- step 1
-- -- ALTER TABLE books_book RENAME TO books_book_old;

-- -- -- step 2
-- -- CREATE TABLE books_book (
-- --     id BIGINT NOT NULL,
-- --     title VARCHAR(200),
-- --     author VARCHAR(100),
-- --     published_date DATE,
-- --     isbn VARCHAR(13),
-- --     price NUMERIC(6,2),
-- --     category VARCHAR(50),
-- --     is_available BOOLEAN DEFAULT TRUE,
-- --     created_at TIMESTAMP NOT NULL,
-- --     updated_at TIMESTAMP NOT NULL,
-- --     PRIMARY KEY (id, created_at)
-- -- ) PARTITION BY RANGE (created_at);

-- -- --Step 3
-- -- CREATE TABLE books_book_2022 PARTITION OF books_book
-- --     FOR VALUES FROM ('2022-01-01') TO ('2023-01-01');

-- -- CREATE TABLE books_book_2023 PARTITION OF books_book
-- --     FOR VALUES FROM ('2023-01-01') TO ('2024-01-01');

-- -- CREATE TABLE books_book_2024 PARTITION OF books_book
-- --     FOR VALUES FROM ('2024-01-01') TO ('2025-01-01');

-- -- CREATE TABLE books_book_2025 PARTITION OF books_book
-- --     FOR VALUES FROM ('2025-01-01') TO ('2026-01-01');

-- -- ٍ--Step 4
-- -- INSERT INTO books_book
-- -- SELECT * FROM books_book_old

-- -- ٍ--Step 5

-- CREATE OR REPLACE FUNCTION create_partition_if_not_exists()
-- RETURNS TRIGGER AS $$
-- DECLARE
--     y INT;
--     pname TEXT;
--     start_d DATE;
--     end_d DATE;
-- BEGIN
--     y := EXTRACT(YEAR FROM NEW.created_at);
--     pname := 'books_book_' || y;
--     start_d := (y || '-01-01')::date;
--     end_d   := ((y+1) || '-01-01')::date;

--     IF NOT EXISTS (SELECT 1 FROM pg_class WHERE relname = pname) THEN
--         EXECUTE format('CREATE TABLE %I PARTITION OF books_book FOR VALUES FROM (%L) TO (%L)',
--             pname, start_d, end_d);
--         EXECUTE format('CREATE INDEX %I ON %I (created_at)', pname || '_created_at_idx', pname);
--     END IF;

--     RETURN NEW;
-- END;
-- $$ LANGUAGE plpgsql;

-- CREATE TRIGGER trigger_create_partition_before_insert
-- BEFORE INSERT ON books_book
-- FOR EACH ROW
-- EXECUTE FUNCTION create_partition_if_not_exists();


-- Step 6

-- SELECT * FROM pg_inherits
-- WHERE inhparent = 'books_book'::regclass;

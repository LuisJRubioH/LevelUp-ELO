-- Spec 010, task T066: rollback of migration 22 (PostgreSQL). Run by the owner, never by an agent,
-- after a backup, and only in the first hours: it is refused once a row has been written.
-- It drops the twelve univ_ tables and removes the row of version 22 only. The row of version 21
-- is Colegio's and is never touched. One transaction: it does everything or nothing.
--   psql "$MIGRATION_DATABASE_URL" -v ON_ERROR_STOP=1 -f specs/010-universidad/rollback-22.sql
-- Then deploy the previous build: the current one would create the tables again at its next start.
DO $$
DECLARE
    univ_table TEXT;
    has_rows BOOLEAN;
BEGIN
    PERFORM pg_advisory_xact_lock(12345);  -- the lock the migration takes

    IF (SELECT COALESCE(MAX(version), 0) FROM schema_versions) <> 22 THEN
        RAISE EXCEPTION 'No se revierte: 22 no es la version mas alta';
    END IF;

    FOREACH univ_table IN ARRAY ARRAY[
        'univ_responses', 'univ_submissions', 'univ_quiz_items', 'univ_quizzes', 'univ_item_keys',
        'univ_items', 'univ_resource_views', 'univ_resources', 'univ_topics', 'univ_units',
        'univ_enrollments', 'univ_courses'
    ] LOOP
        EXECUTE format('LOCK TABLE %I IN ACCESS EXCLUSIVE MODE', univ_table);
        EXECUTE format('SELECT EXISTS (SELECT 1 FROM %I)', univ_table) INTO has_rows;
        IF has_rows THEN
            RAISE EXCEPTION 'No se revierte: % tiene filas', univ_table;
        END IF;
    END LOOP;

    -- Dependents first; no CASCADE, so anything else that depends on them stops the rollback.
    DROP TABLE univ_responses;
    DROP TABLE univ_submissions;
    DROP TABLE univ_quiz_items;
    DROP TABLE univ_quizzes;
    DROP TABLE univ_item_keys;
    DROP TABLE univ_items;
    DROP TABLE univ_resource_views;
    DROP TABLE univ_resources;
    DROP TABLE univ_topics;
    DROP TABLE univ_units;
    DROP TABLE univ_enrollments;
    DROP TABLE univ_courses;

    DELETE FROM schema_versions WHERE version = 22;
END $$;

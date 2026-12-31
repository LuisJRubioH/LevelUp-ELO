"""
Spec 010: the schema of the University level — migration 22, both engines in one file.

Twelve `univ_` tables, additive and idempotent. Nothing here reads or changes a table of another
level. The repositories take these classes as mixins and call them from `_run_migration`;
`scripts/db_sync_check.py` reads this file to compare the two engines.

Times are written by the code in UTC without zone; `CURRENT_TIMESTAMP` is only a fallback.
"""


class UnivSchemaSQLite:
    def _create_univ_tables(self, cursor):
        """Spec 010 migration 22 (plan § Data Model): the twelve tables of the University level.
        No foreign key to `users` (D12). One literal per statement: `db_sync_check.py` reads them.
        """
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                teacher_id INTEGER NOT NULL,
                code TEXT NOT NULL,
                name TEXT NOT NULL,
                term TEXT NOT NULL,
                invite_code TEXT,
                invite_revoked_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_enrollments (
                course_id INTEGER NOT NULL REFERENCES univ_courses(id),
                user_id INTEGER NOT NULL,
                display_name TEXT,
                student_code TEXT NOT NULL CHECK (length(student_code) BETWEEN 1 AND 40),
                enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                removed_at TIMESTAMP,
                PRIMARY KEY (course_id, user_id)
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_units (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_id INTEGER NOT NULL REFERENCES univ_courses(id),
                position INTEGER NOT NULL,
                title TEXT NOT NULL,
                published INTEGER NOT NULL DEFAULT 0 CHECK (published IN (0, 1)),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                unit_id INTEGER NOT NULL REFERENCES univ_units(id),
                position INTEGER NOT NULL,
                title TEXT NOT NULL,
                published INTEGER NOT NULL DEFAULT 1 CHECK (published IN (0, 1)),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_resources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                unit_id INTEGER NOT NULL REFERENCES univ_units(id),
                topic_id INTEGER REFERENCES univ_topics(id),
                position INTEGER NOT NULL,
                kind TEXT NOT NULL CHECK (kind IN ('youtube', 'pdf', 'link')),
                title TEXT,
                youtube_id TEXT CHECK (length(youtube_id) = 11),
                url TEXT CHECK (length(url) <= 2000 AND substr(url, 1, 8) = 'https://'),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                CHECK ((kind = 'youtube' AND youtube_id IS NOT NULL AND url IS NULL)
                    OR (kind <> 'youtube' AND url IS NOT NULL AND youtube_id IS NULL))
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_resource_views (
                resource_id INTEGER NOT NULL REFERENCES univ_resources(id) ON DELETE CASCADE,
                user_id INTEGER NOT NULL,
                seen_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (resource_id, user_id)
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_id INTEGER NOT NULL REFERENCES univ_courses(id),
                unit_id INTEGER NOT NULL REFERENCES univ_units(id),
                topic_id INTEGER REFERENCES univ_topics(id),
                item_key TEXT NOT NULL CHECK (length(item_key) BETWEEN 1 AND 64),
                position INTEGER NOT NULL,
                kind TEXT NOT NULL CHECK (kind IN ('practice', 'exam')),
                answer_type TEXT NOT NULL CHECK (answer_type IN ('choice', 'numeric')),
                statement TEXT NOT NULL,
                options TEXT,
                fixed_order INTEGER NOT NULL DEFAULT 0 CHECK (fixed_order IN (0, 1)),
                explanation TEXT,
                source TEXT CHECK (length(source) <= 120),
                figure TEXT CHECK (length(figure) <= 200),
                points INTEGER NOT NULL DEFAULT 1 CHECK (points BETWEEN 1 AND 10),
                retired_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_item_keys (
                item_id INTEGER NOT NULL REFERENCES univ_items(id),
                correct_index INTEGER,
                expected_value REAL,
                tolerance_kind TEXT CHECK (tolerance_kind IN ('abs', 'rel')),
                tolerance REAL,
                expected_unit TEXT,
                unit_aliases TEXT,
                PRIMARY KEY (item_id),
                CHECK ((correct_index IS NULL) <> (expected_value IS NULL))
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_quizzes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_id INTEGER NOT NULL REFERENCES univ_courses(id),
                unit_id INTEGER REFERENCES univ_units(id),
                title TEXT NOT NULL,
                instructions TEXT,
                time_limit_min INTEGER NOT NULL CHECK (time_limit_min BETWEEN 1 AND 240),
                max_attempts INTEGER NOT NULL CHECK (max_attempts BETWEEN 1 AND 5),
                opens_at TIMESTAMP NOT NULL,
                closes_at TIMESTAMP NOT NULL,
                release_mode TEXT NOT NULL CHECK (release_mode IN ('manual', 'on_close')),
                shuffle_items INTEGER NOT NULL DEFAULT 0 CHECK (shuffle_items IN (0, 1)),
                shuffle_options INTEGER NOT NULL DEFAULT 0 CHECK (shuffle_options IN (0, 1)),
                status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'published', 'closed')),
                closed_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_quiz_items (
                quiz_id INTEGER NOT NULL REFERENCES univ_quizzes(id),
                item_id INTEGER NOT NULL REFERENCES univ_items(id),
                position INTEGER NOT NULL,
                points INTEGER NOT NULL CHECK (points BETWEEN 1 AND 10),
                PRIMARY KEY (quiz_id, item_id)
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_submissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                quiz_id INTEGER NOT NULL REFERENCES univ_quizzes(id),
                user_id INTEGER NOT NULL,
                attempt_no INTEGER NOT NULL CHECK (attempt_no >= 1),
                status TEXT NOT NULL DEFAULT 'in_progress'
                CHECK (status IN ('in_progress', 'submitted', 'expired')),
                started_at TIMESTAMP NOT NULL,
                deadline_at TIMESTAMP NOT NULL,
                submitted_at TIMESTAMP,
                item_order TEXT NOT NULL,
                score_points INTEGER,
                max_points INTEGER NOT NULL,
                grade_tenths INTEGER CHECK (grade_tenths BETWEEN 0 AND 50),
                released_at TIMESTAMP,
                released_by INTEGER
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                item_id INTEGER NOT NULL REFERENCES univ_items(id),
                context TEXT NOT NULL,
                submission_id INTEGER REFERENCES univ_submissions(id),
                request_id TEXT,
                selected_index INTEGER,
                numeric_text TEXT CHECK (length(numeric_text) <= 200),
                numeric_value REAL,
                unit_text TEXT CHECK (length(unit_text) <= 40),
                is_correct INTEGER CHECK (is_correct IN (0, 1)),
                points_awarded INTEGER,
                answered_at TIMESTAMP NOT NULL,
                CHECK ((context = 'quiz' AND submission_id IS NOT NULL)
                OR (context = 'practice' AND submission_id IS NULL)),
                CHECK (selected_index IS NOT NULL OR numeric_text IS NOT NULL)
            )
            """
        )
        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_univ_courses_teacher_code_term"
            " ON univ_courses (teacher_id, code, term)"
        )
        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_univ_courses_invite_code"
            " ON univ_courses (invite_code)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_univ_enrollments_user" " ON univ_enrollments (user_id)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_univ_enrollments_student_code"
            " ON univ_enrollments (course_id, student_code)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_univ_units_course"
            " ON univ_units (course_id, position)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_univ_topics_unit" " ON univ_topics (unit_id, position)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_univ_resources_unit"
            " ON univ_resources (unit_id, topic_id, position)"
        )
        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_univ_items_key"
            " ON univ_items (course_id, item_key)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_univ_items_unit"
            " ON univ_items (unit_id, topic_id, kind, position)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_univ_quizzes_course"
            " ON univ_quizzes (course_id, status)"
        )
        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_univ_submissions_attempt"
            " ON univ_submissions (quiz_id, user_id, attempt_no)"
        )
        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_univ_responses_submission"
            " ON univ_responses (submission_id, item_id)"
        )
        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_univ_responses_request"
            " ON univ_responses (user_id, request_id)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_univ_responses_history"
            " ON univ_responses (user_id, item_id, answered_at)"
        )


class UnivSchemaPostgres:
    def _create_univ_tables(self, cursor):
        """Spec 010 migration 22 (plan § Data Model): the twelve tables of the University level.
        No foreign key to `users` (D12). One literal per statement: `db_sync_check.py` reads them.
        """
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_courses (
                id SERIAL PRIMARY KEY,
                teacher_id INTEGER NOT NULL,
                code TEXT NOT NULL,
                name TEXT NOT NULL,
                term TEXT NOT NULL,
                invite_code TEXT,
                invite_revoked_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_enrollments (
                course_id INTEGER NOT NULL REFERENCES univ_courses(id),
                user_id INTEGER NOT NULL,
                display_name TEXT,
                student_code TEXT NOT NULL CHECK (length(student_code) BETWEEN 1 AND 40),
                enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                removed_at TIMESTAMP,
                PRIMARY KEY (course_id, user_id)
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_units (
                id SERIAL PRIMARY KEY,
                course_id INTEGER NOT NULL REFERENCES univ_courses(id),
                position INTEGER NOT NULL,
                title TEXT NOT NULL,
                published INTEGER NOT NULL DEFAULT 0 CHECK (published IN (0, 1)),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_topics (
                id SERIAL PRIMARY KEY,
                unit_id INTEGER NOT NULL REFERENCES univ_units(id),
                position INTEGER NOT NULL,
                title TEXT NOT NULL,
                published INTEGER NOT NULL DEFAULT 1 CHECK (published IN (0, 1)),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_resources (
                id SERIAL PRIMARY KEY,
                unit_id INTEGER NOT NULL REFERENCES univ_units(id),
                topic_id INTEGER REFERENCES univ_topics(id),
                position INTEGER NOT NULL,
                kind TEXT NOT NULL CHECK (kind IN ('youtube', 'pdf', 'link')),
                title TEXT,
                youtube_id TEXT CHECK (length(youtube_id) = 11),
                url TEXT CHECK (length(url) <= 2000 AND substr(url, 1, 8) = 'https://'),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                CHECK ((kind = 'youtube' AND youtube_id IS NOT NULL AND url IS NULL)
                    OR (kind <> 'youtube' AND url IS NOT NULL AND youtube_id IS NULL))
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_resource_views (
                resource_id INTEGER NOT NULL REFERENCES univ_resources(id) ON DELETE CASCADE,
                user_id INTEGER NOT NULL,
                seen_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (resource_id, user_id)
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_items (
                id SERIAL PRIMARY KEY,
                course_id INTEGER NOT NULL REFERENCES univ_courses(id),
                unit_id INTEGER NOT NULL REFERENCES univ_units(id),
                topic_id INTEGER REFERENCES univ_topics(id),
                item_key TEXT NOT NULL CHECK (length(item_key) BETWEEN 1 AND 64),
                position INTEGER NOT NULL,
                kind TEXT NOT NULL CHECK (kind IN ('practice', 'exam')),
                answer_type TEXT NOT NULL CHECK (answer_type IN ('choice', 'numeric')),
                statement TEXT NOT NULL,
                options TEXT,
                fixed_order INTEGER NOT NULL DEFAULT 0 CHECK (fixed_order IN (0, 1)),
                explanation TEXT,
                source TEXT CHECK (length(source) <= 120),
                figure TEXT CHECK (length(figure) <= 200),
                points INTEGER NOT NULL DEFAULT 1 CHECK (points BETWEEN 1 AND 10),
                retired_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_item_keys (
                item_id INTEGER NOT NULL REFERENCES univ_items(id),
                correct_index INTEGER,
                expected_value DOUBLE PRECISION,
                tolerance_kind TEXT CHECK (tolerance_kind IN ('abs', 'rel')),
                tolerance DOUBLE PRECISION,
                expected_unit TEXT,
                unit_aliases TEXT,
                PRIMARY KEY (item_id),
                CHECK ((correct_index IS NULL) <> (expected_value IS NULL))
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_quizzes (
                id SERIAL PRIMARY KEY,
                course_id INTEGER NOT NULL REFERENCES univ_courses(id),
                unit_id INTEGER REFERENCES univ_units(id),
                title TEXT NOT NULL,
                instructions TEXT,
                time_limit_min INTEGER NOT NULL CHECK (time_limit_min BETWEEN 1 AND 240),
                max_attempts INTEGER NOT NULL CHECK (max_attempts BETWEEN 1 AND 5),
                opens_at TIMESTAMP NOT NULL,
                closes_at TIMESTAMP NOT NULL,
                release_mode TEXT NOT NULL CHECK (release_mode IN ('manual', 'on_close')),
                shuffle_items INTEGER NOT NULL DEFAULT 0 CHECK (shuffle_items IN (0, 1)),
                shuffle_options INTEGER NOT NULL DEFAULT 0 CHECK (shuffle_options IN (0, 1)),
                status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'published', 'closed')),
                closed_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_quiz_items (
                quiz_id INTEGER NOT NULL REFERENCES univ_quizzes(id),
                item_id INTEGER NOT NULL REFERENCES univ_items(id),
                position INTEGER NOT NULL,
                points INTEGER NOT NULL CHECK (points BETWEEN 1 AND 10),
                PRIMARY KEY (quiz_id, item_id)
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_submissions (
                id SERIAL PRIMARY KEY,
                quiz_id INTEGER NOT NULL REFERENCES univ_quizzes(id),
                user_id INTEGER NOT NULL,
                attempt_no INTEGER NOT NULL CHECK (attempt_no >= 1),
                status TEXT NOT NULL DEFAULT 'in_progress'
                CHECK (status IN ('in_progress', 'submitted', 'expired')),
                started_at TIMESTAMP NOT NULL,
                deadline_at TIMESTAMP NOT NULL,
                submitted_at TIMESTAMP,
                item_order TEXT NOT NULL,
                score_points INTEGER,
                max_points INTEGER NOT NULL,
                grade_tenths INTEGER CHECK (grade_tenths BETWEEN 0 AND 50),
                released_at TIMESTAMP,
                released_by INTEGER
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS univ_responses (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                item_id INTEGER NOT NULL REFERENCES univ_items(id),
                context TEXT NOT NULL,
                submission_id INTEGER REFERENCES univ_submissions(id),
                request_id TEXT,
                selected_index INTEGER,
                numeric_text TEXT CHECK (length(numeric_text) <= 200),
                numeric_value DOUBLE PRECISION,
                unit_text TEXT CHECK (length(unit_text) <= 40),
                is_correct INTEGER CHECK (is_correct IN (0, 1)),
                points_awarded INTEGER,
                answered_at TIMESTAMP NOT NULL,
                CHECK ((context = 'quiz' AND submission_id IS NOT NULL)
                OR (context = 'practice' AND submission_id IS NULL)),
                CHECK (selected_index IS NOT NULL OR numeric_text IS NOT NULL)
            )
            """
        )
        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_univ_courses_teacher_code_term"
            " ON univ_courses (teacher_id, code, term)"
        )
        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_univ_courses_invite_code"
            " ON univ_courses (invite_code)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_univ_enrollments_user" " ON univ_enrollments (user_id)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_univ_enrollments_student_code"
            " ON univ_enrollments (course_id, student_code)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_univ_units_course"
            " ON univ_units (course_id, position)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_univ_topics_unit" " ON univ_topics (unit_id, position)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_univ_resources_unit"
            " ON univ_resources (unit_id, topic_id, position)"
        )
        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_univ_items_key"
            " ON univ_items (course_id, item_key)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_univ_items_unit"
            " ON univ_items (unit_id, topic_id, kind, position)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_univ_quizzes_course"
            " ON univ_quizzes (course_id, status)"
        )
        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_univ_submissions_attempt"
            " ON univ_submissions (quiz_id, user_id, attempt_no)"
        )
        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_univ_responses_submission"
            " ON univ_responses (submission_id, item_id)"
        )
        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_univ_responses_request"
            " ON univ_responses (user_id, request_id)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_univ_responses_history"
            " ON univ_responses (user_id, item_id, answered_at)"
        )

        # Spec 010 FR-002: row-level security with no policy, and nothing for the Data API's roles,
        # on each table and sequence by name (never `IN SCHEMA`, which would reach other levels).
        # A role that does not exist (CI, a local database) is skipped.
        cursor.execute("ALTER TABLE univ_courses ENABLE ROW LEVEL SECURITY")
        cursor.execute("ALTER TABLE univ_enrollments ENABLE ROW LEVEL SECURITY")
        cursor.execute("ALTER TABLE univ_units ENABLE ROW LEVEL SECURITY")
        cursor.execute("ALTER TABLE univ_topics ENABLE ROW LEVEL SECURITY")
        cursor.execute("ALTER TABLE univ_resources ENABLE ROW LEVEL SECURITY")
        cursor.execute("ALTER TABLE univ_resource_views ENABLE ROW LEVEL SECURITY")
        cursor.execute("ALTER TABLE univ_items ENABLE ROW LEVEL SECURITY")
        cursor.execute("ALTER TABLE univ_item_keys ENABLE ROW LEVEL SECURITY")
        cursor.execute("ALTER TABLE univ_quizzes ENABLE ROW LEVEL SECURITY")
        cursor.execute("ALTER TABLE univ_quiz_items ENABLE ROW LEVEL SECURITY")
        cursor.execute("ALTER TABLE univ_submissions ENABLE ROW LEVEL SECURITY")
        cursor.execute("ALTER TABLE univ_responses ENABLE ROW LEVEL SECURITY")
        cursor.execute(
            """
            DO $$
            DECLARE api_role TEXT;
            BEGIN
                FOREACH api_role IN ARRAY ARRAY['anon', 'authenticated', 'service_role'] LOOP
                    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = api_role) THEN
                        EXECUTE format('REVOKE ALL ON TABLE '
                            'univ_courses, '
                            'univ_enrollments, '
                            'univ_units, '
                            'univ_topics, '
                            'univ_resources, '
                            'univ_resource_views, '
                            'univ_items, '
                            'univ_item_keys, '
                            'univ_quizzes, '
                            'univ_quiz_items, '
                            'univ_submissions, '
                            'univ_responses '
                            'FROM %I', api_role);
                        EXECUTE format('REVOKE ALL ON SEQUENCE '
                            'univ_courses_id_seq, '
                            'univ_units_id_seq, '
                            'univ_topics_id_seq, '
                            'univ_resources_id_seq, '
                            'univ_items_id_seq, '
                            'univ_quizzes_id_seq, '
                            'univ_submissions_id_seq, '
                            'univ_responses_id_seq '
                            'FROM %I', api_role);
                    END IF;
                END LOOP;
            END $$
            """
        )

"""Spec 010: the University methods of `SQLiteRepository` (mirrored in `univ_postgres.py`).

Only `univ_` tables, plus the signed-in user's own row (FR-008). Times arrive from the service,
in UTC without zone.
"""

import sqlite3


class UnivSQLite:
    def _univ_rows(self, sql, params=()):
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.row_factory = sqlite3.Row
            cursor.execute(sql, params)
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    def _univ_write(self, *statements):
        """Runs the statements in one transaction; returns the rows each one changed."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            changed = []
            for sql, params in statements:
                cursor.execute(sql, params)
                changed.append(cursor.rowcount)
            conn.commit()
            return changed
        finally:
            conn.close()

    def univ_get_own_user(self, user_id):
        rows = self._univ_rows(
            "SELECT role, approved, observer_institution, education_level, display_name "
            "FROM users WHERE id = ?",
            (user_id,),
        )
        return rows[0] if rows else None

    # ── Courses (teacher) ──

    def univ_create_course(self, teacher_id, code, name, term, invite_code, now):
        """The new id, or `None` when the triple or the invitation code is already taken."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO univ_courses (teacher_id, code, name, term, invite_code, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT DO NOTHING",
                (teacher_id, code, name, term, invite_code, now),
            )
            course_id = cursor.lastrowid if cursor.rowcount == 1 else None
            conn.commit()
            return course_id
        finally:
            conn.close()

    def univ_course_exists(self, teacher_id, code, term):
        return bool(
            self._univ_rows(
                "SELECT 1 AS found FROM univ_courses "
                "WHERE teacher_id = ? AND code = ? AND term = ?",
                (teacher_id, code, term),
            )
        )

    def univ_get_teacher_courses(self, teacher_id):
        return self._univ_rows(
            "SELECT id, code, name, term, invite_code, invite_revoked_at FROM univ_courses "
            "WHERE teacher_id = ? ORDER BY term DESC, name, id",
            (teacher_id,),
        )

    def univ_get_teacher_course(self, course_id, teacher_id):
        rows = self._univ_rows(
            "SELECT id, code, name, term, invite_code, invite_revoked_at FROM univ_courses "
            "WHERE id = ? AND teacher_id = ?",
            (course_id, teacher_id),
        )
        return rows[0] if rows else None

    def univ_set_invite_code(self, course_id, teacher_id, invite_code):
        """False when another course holds the code."""
        try:
            changed = self._univ_write(
                (
                    "UPDATE univ_courses SET invite_code = ?, invite_revoked_at = NULL "
                    "WHERE id = ? AND teacher_id = ?",
                    (invite_code, course_id, teacher_id),
                )
            )
        except sqlite3.IntegrityError:
            return False
        return changed[0] == 1

    def univ_revoke_invite_code(self, course_id, teacher_id, now):
        self._univ_write(
            (
                "UPDATE univ_courses SET invite_revoked_at = ? "
                "WHERE id = ? AND teacher_id = ? AND invite_revoked_at IS NULL",
                (now, course_id, teacher_id),
            )
        )

    # ── Enrolment (student) ──

    def univ_redeem_code(self, invite_code, user_id, display_name, student_code, now):
        """The course the live code opens, or `None`. A removed student is enrolled again with
        the original date; an active enrolment is left as it is (FR-012, FR-014). One
        transaction: the code cannot be deactivated between the check and the enrolment."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.row_factory = sqlite3.Row
            cursor.execute("BEGIN IMMEDIATE")
            cursor.execute(
                "SELECT id, code, name, term FROM univ_courses "
                "WHERE invite_code = ? AND invite_revoked_at IS NULL",
                (invite_code,),
            )
            course = cursor.fetchone()
            if course is None:
                return None
            cursor.execute(
                "UPDATE univ_enrollments SET removed_at = NULL, student_code = ?, "
                "display_name = ? "
                "WHERE course_id = ? AND user_id = ? AND removed_at IS NOT NULL",
                (student_code, display_name, course["id"], user_id),
            )
            cursor.execute(
                "INSERT INTO univ_enrollments "
                "(course_id, user_id, display_name, student_code, enrolled_at) "
                "VALUES (?, ?, ?, ?, ?) ON CONFLICT (course_id, user_id) DO NOTHING",
                (course["id"], user_id, display_name, student_code, now),
            )
            conn.commit()
            return dict(course)
        finally:
            conn.close()

    def univ_get_student_courses(self, user_id):
        return self._univ_rows(
            "SELECT c.id, c.code, c.name, c.term FROM univ_enrollments e "
            "JOIN univ_courses c ON c.id = e.course_id "
            "WHERE e.user_id = ? AND e.removed_at IS NULL ORDER BY c.term DESC, c.name, c.id",
            (user_id,),
        )

    def univ_refresh_display_name(self, user_id, display_name):
        self._univ_write(
            (
                "UPDATE univ_enrollments SET display_name = ? "
                "WHERE user_id = ? AND display_name IS NOT ?",
                (display_name, user_id, display_name),
            )
        )

    # ── Roster (teacher; the service checks who owns the course) ──

    def univ_get_roster(self, course_id):
        return self._univ_rows(
            "SELECT user_id, display_name, student_code, enrolled_at FROM univ_enrollments "
            "WHERE course_id = ? AND removed_at IS NULL ORDER BY enrolled_at, user_id",
            (course_id,),
        )

    def univ_set_student_code(self, course_id, user_id, student_code):
        return (
            self._univ_write(
                (
                    "UPDATE univ_enrollments SET student_code = ? "
                    "WHERE course_id = ? AND user_id = ? AND removed_at IS NULL",
                    (student_code, course_id, user_id),
                )
            )[0]
            == 1
        )

    def univ_remove_student(self, course_id, user_id, now):
        return (
            self._univ_write(
                (
                    "UPDATE univ_enrollments SET removed_at = ? "
                    "WHERE course_id = ? AND user_id = ? AND removed_at IS NULL",
                    (now, course_id, user_id),
                )
            )[0]
            == 1
        )


from database.db import get_connection

def initialize_progress(user_id, career_name, skills):
    """Create pending progress records without resetting completed skills."""

    connection = get_connection()
    cursor = connection.cursor()

    try:
        for skill in skills:
            cursor.execute(
                """
                INSERT INTO learning_progress
                    (user_id, career_name, skill_name, is_completed)
                VALUES (%s, %s, %s, FALSE)
                ON DUPLICATE KEY UPDATE
                    skill_name = VALUES(skill_name)
                """,
                (user_id, career_name, skill)
            )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()



def save_progress(user_id, career_name, skill_name, is_completed):
    """Save or update one student's learning activity."""

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO learning_progress
                (user_id, career_name, skill_name, is_completed)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                is_completed = VALUES(is_completed),
                updated_at = CURRENT_TIMESTAMP
            """,
            (user_id, career_name, skill_name, is_completed)
        )

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def get_progress(user_id, career_name):
    """Get saved learning activities for one student and career."""

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT skill_name, is_completed
            FROM learning_progress
            WHERE user_id = %s AND career_name = %s
            """,
            (user_id, career_name)
        )

        records = cursor.fetchall()

        return {
            record["skill_name"]: bool(record["is_completed"])
            for record in records
        }

    finally:
        cursor.close()
        connection.close()


def get_all_progress(user_id):
    """Get all saved learning progress for one student."""

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT career_name, skill_name, is_completed, updated_at
            FROM learning_progress
            WHERE user_id = %s
            ORDER BY career_name, skill_name
            """,
            (user_id,)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()

import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    return psycopg2.connect(DATABASE_URL)


def create_user(username, email, password):
    with get_connection() as conn:
        with conn.cursor() as curr:
            curr.execute("""
                INSERT INTO users (username, email, password)
                VALUES (%s, %s, %s)
            """, (username, email, password))


def get_user_by_email(email):
    with get_connection() as conn:
        with conn.cursor() as curr:
            curr.execute("""
                SELECT id, username, email, password
                FROM users
                WHERE email = %s
            """, (email,))

            return curr.fetchone()


def get_user_by_username(username):
    with get_connection() as conn:
        with conn.cursor() as curr:
            curr.execute("""
                SELECT id, username, email, password
                FROM users
                WHERE username = %s
            """, (username,))

            return curr.fetchone()


def insert_url(original_url, short_code, user_id):
    with get_connection() as conn:
        with conn.cursor() as curr:
            curr.execute("""
                INSERT INTO urls (
                    original_url,
                    short_code,
                    user_id
                )
                VALUES (%s, %s, %s)
            """, (original_url, short_code, user_id))


def get_url(short_code):
    with get_connection() as conn:
        with conn.cursor() as curr:
            curr.execute("""
                SELECT id, user_id, original_url, short_code, visit_count
                FROM urls
                WHERE short_code = %s
            """, (short_code,))

            return curr.fetchone()


def increment_visit_count(short_code):
    with get_connection() as conn:
        with conn.cursor() as curr:
            curr.execute("""
                UPDATE urls
                SET visit_count = visit_count + 1
                WHERE short_code = %s
            """, (short_code,))


def get_all_urls(user_id):
    with get_connection() as conn:
        with conn.cursor() as curr:
            curr.execute("""
                SELECT original_url, short_code, visit_count
                FROM urls
                WHERE user_id = %s
                ORDER BY id DESC
            """, (user_id,))

            return curr.fetchall()


def delete_url(short_code, user_id):
    with get_connection() as conn:
        with conn.cursor() as curr:
            curr.execute("""
                DELETE FROM urls
                WHERE short_code = %s
                AND user_id = %s
            """, (short_code, user_id))

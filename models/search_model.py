import time
import psycopg
from config import get_db_connection


def search_users(pattern: str) -> tuple[list, str]:
    """Пошук у таблиці Users за ПІБ, ІПН або email (ILIKE)."""
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            sql_pattern = f"%{pattern}%"
            query = """
            SELECT user_id, full_name, tax_number, email
            FROM Users
            WHERE full_name ILIKE %s
               OR tax_number ILIKE %s
               OR email ILIKE %s
            ORDER BY user_id
            LIMIT 50;
            """

            start_time = time.perf_counter()
            cursor.execute(query, (sql_pattern, sql_pattern, sql_pattern))
            results = cursor.fetchall()
            elapsed_ms = (time.perf_counter() - start_time) * 1000

            return results, f"[Users] Знайдено {len(results)} записів за {elapsed_ms:.2f} мс."
    except psycopg.Error as error:
        return [], f"[Помилка пошуку в Users]: {error}"
    finally:
        connection.close()


def search_document_types(pattern: str) -> tuple[list, str]:
    """Пошук у таблиці DocumentType за назвою або описом (ILIKE)."""
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            sql_pattern = f"%{pattern}%"
            query = """
            SELECT type_id, name, description
            FROM DocumentType
            WHERE name ILIKE %s
               OR description ILIKE %s
            ORDER BY type_id
            LIMIT 50;
            """

            start_time = time.perf_counter()
            cursor.execute(query, (sql_pattern, sql_pattern))
            results = cursor.fetchall()
            elapsed_ms = (time.perf_counter() - start_time) * 1000

            return results, f"[DocumentType] Знайдено {len(results)} записів за {elapsed_ms:.2f} мс."
    except psycopg.Error as error:
        return [], f"[Помилка пошуку в DocumentType]: {error}"
    finally:
        connection.close()


def search_documents(pattern: str, start_date: str | None = None, end_date: str | None = None) -> tuple[list, str]:
    """Пошук у таблиці Document за номером/назвою/змістом та опціональним діапазоном дат."""
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            sql_pattern = f"%{pattern}%"
            query = """
            SELECT d.doc_id, d.doc_number, d.title, d.created_at,
                   u.full_name AS author_name,
                   dt.name AS type_name
            FROM Document d
            JOIN Users u ON d.author_id = u.user_id
            JOIN DocumentType dt ON d.type_id = dt.type_id
            WHERE (d.doc_number ILIKE %s OR d.title ILIKE %s OR d.content ILIKE %s)
              AND (%s::timestamptz IS NULL OR d.created_at >= %s::timestamptz)
              AND (%s::timestamptz IS NULL OR d.created_at <= %s::timestamptz)
            ORDER BY d.created_at DESC
            LIMIT 50;
            """

            start_time = time.perf_counter()
            cursor.execute(
                query,
                (sql_pattern, sql_pattern, sql_pattern, start_date, start_date, end_date, end_date),
            )
            results = cursor.fetchall()
            elapsed_ms = (time.perf_counter() - start_time) * 1000

            return results, f"[Document] Знайдено {len(results)} записів за {elapsed_ms:.2f} мс."
    except psycopg.Error as error:
        return [], f"[Помилка пошуку в Document]: {error}"
    finally:
        connection.close()


def search_signatures(pattern: str) -> tuple[list, str]:
    """Пошук у таблиці DocumentSignature за статусом або хешем підпису (ILIKE)."""
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            sql_pattern = f"%{pattern}%"
            query = """
            SELECT user_id, doc_id, signed_at, signature_hash, status
            FROM DocumentSignature
            WHERE status ILIKE %s
               OR signature_hash ILIKE %s
            ORDER BY signed_at DESC
            LIMIT 50;
            """

            start_time = time.perf_counter()
            cursor.execute(query, (sql_pattern, sql_pattern))
            results = cursor.fetchall()
            elapsed_ms = (time.perf_counter() - start_time) * 1000

            return results, f"[DocumentSignature] Знайдено {len(results)} записів за {elapsed_ms:.2f} мс."
    except psycopg.Error as error:
        return [], f"[Помилка пошуку в DocumentSignature]: {error}"
    finally:
        connection.close()


def search_document_stats_by_author(min_docs_count: int) -> tuple[list, str]:
    """Агрегований запит: кількість документів по кожному автору (GROUP BY / HAVING)."""
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            query = """
            SELECT u.user_id, u.full_name, u.tax_number, COUNT(d.doc_id) AS doc_count
            FROM Users u
            LEFT JOIN Document d ON u.user_id = d.author_id
            GROUP BY u.user_id, u.full_name, u.tax_number
            HAVING COUNT(d.doc_id) >= %s
            ORDER BY doc_count DESC;
            """

            start_time = time.perf_counter()
            cursor.execute(query, (min_docs_count,))
            results = cursor.fetchall()
            elapsed_ms = (time.perf_counter() - start_time) * 1000

            return results, f"[Статистика авторів] Знайдено {len(results)} рядків за {elapsed_ms:.2f} мс."
    except psycopg.Error as error:
        return [], f"[Помилка групування та пошуку]: {error}"
    finally:
        connection.close()
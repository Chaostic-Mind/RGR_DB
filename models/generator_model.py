import time
import psycopg
from config import get_db_connection


def generate_users(record_count: int) -> int:
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            query = """
            INSERT INTO Users (full_name, tax_number, email)
            SELECT
                (ARRAY['Коваленко', 'Мельник', 'Шевченко', 'Бондаренко', 'Ткаченко', 'Лисенко'])[1 + (trunc(random() * 6)::int)]
                || ' ' ||
                (ARRAY['Олександр', 'Тетяна', 'Дмитро', 'Олена', 'Максим', 'Ірина'])[1 + (trunc(random() * 6)::int)]
                || ' ' ||
                (ARRAY['Іванович', 'Сергіївна', 'Петрович', 'Олександрівна', 'Андрійович', 'Миколаївна'])[1 + (trunc(random() * 6)::int)]
                AS full_name,
                lpad((1000000000 + i)::text, 10, '0') AS tax_number,
                'gen_user_' || i || '_' || trunc(random() * 1000000)::int || '@doc.ua' AS email
            FROM generate_series(1, %s) AS i
            ON CONFLICT (tax_number) DO NOTHING;
            """
            cursor.execute(query, (record_count,))
            inserted = cursor.rowcount
            connection.commit()
            return inserted
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def generate_document_types(record_count: int) -> int:
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            query = """
            INSERT INTO DocumentType (name, description)
            SELECT
                (ARRAY['Наказ', 'Договір', 'Акт', 'Регламент', 'Звіт', 'Довідка'])[1 + (i %% 6)]
                || ' #' || i AS name,
                'Згенерований опис для типу документа #' || i AS description
            FROM generate_series(1, %s) AS i
            ON CONFLICT (name) DO NOTHING;
            """
            cursor.execute(query, (record_count,))
            inserted = cursor.rowcount
            connection.commit()
            return inserted
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def generate_documents(record_count: int) -> int:
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            query = """
            INSERT INTO Document (doc_number, title, content, created_at, author_id, type_id)
            SELECT
                'DOC-' || i || '-' || trunc(random() * 1000000)::int AS doc_number,
                'Згенерований документ №' || i AS title,
                'Текст тестового документу номер ' || i AS content,
                NOW() - (random() * INTERVAL '365 days') AS created_at,
                (SELECT user_id FROM Users ORDER BY random() LIMIT 1) AS author_id,
                (SELECT type_id FROM DocumentType ORDER BY random() LIMIT 1) AS type_id
            FROM generate_series(1, %s) AS i
            ON CONFLICT (doc_number) DO NOTHING;
            """
            cursor.execute(query, (record_count,))
            inserted = cursor.rowcount
            connection.commit()
            return inserted
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def generate_signatures(record_count: int) -> int:
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            query = """
            INSERT INTO DocumentSignature (user_id, doc_id, signed_at, signature_hash, status)
            SELECT
                pairs.user_id,
                pairs.doc_id,
                NOW() - (random() * INTERVAL '365 days') AS signed_at,
                'sig_' || md5(pairs.user_id::text || '-' || pairs.doc_id::text || '-' || random()::text) AS signature_hash,
                CASE WHEN random() < 0.7 THEN 'Підписано' ELSE 'Очікує' END AS status
            FROM (
                SELECT u.user_id, d.doc_id
                FROM Users u
                CROSS JOIN Document d
                WHERE NOT EXISTS (
                    SELECT 1 FROM DocumentSignature ds
                    WHERE ds.user_id = u.user_id AND ds.doc_id = d.doc_id
                )
                ORDER BY random()
                LIMIT %s
            ) AS pairs
            ON CONFLICT (user_id, doc_id) DO NOTHING;
            """
            cursor.execute(query, (record_count,))
            inserted = cursor.rowcount
            connection.commit()
            return inserted
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def generate_for_target(target: str, record_count: int) -> str:
    """
    Генерує дані для обраної цілі:
    'users' | 'doc_types' | 'documents' | 'signatures' | 'all'.
    """
    try:
        start_time = time.perf_counter()

        if target == "users":
            inserted = generate_users(record_count)
            label = "Users"
        elif target == "doc_types":
            inserted = generate_document_types(record_count)
            label = "DocumentType"
        elif target == "documents":
            inserted = generate_documents(record_count)
            label = "Document"
        elif target == "signatures":
            inserted = generate_signatures(record_count)
            label = "DocumentSignature"
        elif target == "all":
            u_count = generate_users(record_count)
            t_count = generate_document_types(record_count)
            d_count = generate_documents(record_count)
            s_count = generate_signatures(record_count)
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            return (
                f"[Успіх] Генерацію для всіх таблиць завершено за {elapsed_ms:.2f} мс: "
                f"Users +{u_count}, DocumentType +{t_count}, Document +{d_count}, DocumentSignature +{s_count}."
            )
        else:
            return f"[Помилка]: Невідома ціль генерації '{target}'."

        elapsed_ms = (time.perf_counter() - start_time) * 1000
        return f"[Успіх] Додано {inserted} записів у {label} за {elapsed_ms:.2f} мс."

    except psycopg.Error as error:
        return f"[Помилка БД під час генерації]: {error}"
    except Exception as error:
        return f"[Помилка генерації даних]: {error}"
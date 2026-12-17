import time
from datetime import datetime
from sqlalchemy import func, or_, select
from sqlalchemy.exc import SQLAlchemyError

from models.orm_models import Document, DocumentSignature, DocumentType, SessionLocal, User


def _parse_date_bound(value: str | None, is_end: bool = False) -> datetime | None:
    if not value:
        return None
    dt = datetime.fromisoformat(value)
    if len(value) == 10:
        if is_end:
            return dt.replace(hour=23, minute=59, second=59, microsecond=999999)
        return dt.replace(hour=0, minute=0, second=0, microsecond=0)
    return dt


def search_users(pattern: str) -> tuple[list, str]:
    """Пошук у таблиці users за ПІБ, ІПН або email (ILIKE)."""
    session = SessionLocal()
    try:
        sql_pattern = f"%{pattern}%"
        stmt = (
            select(User.user_id, User.full_name, User.tax_number, User.email)
            .where(
                or_(
                    User.full_name.ilike(sql_pattern),
                    User.tax_number.ilike(sql_pattern),
                    User.email.ilike(sql_pattern),
                )
            )
            .order_by(User.user_id)
            .limit(50)
        )

        start_time = time.perf_counter()
        rows = [tuple(row) for row in session.execute(stmt).all()]
        elapsed_ms = (time.perf_counter() - start_time) * 1000

        return rows, f"[Users] Знайдено {len(rows)} записів за {elapsed_ms:.2f} мс."
    except SQLAlchemyError as error:
        return [], f"[Помилка пошуку в Users]: {error}"
    finally:
        session.close()


def search_document_types(pattern: str) -> tuple[list, str]:
    """Пошук у таблиці documenttype за назвою або описом (ILIKE)."""
    session = SessionLocal()
    try:
        sql_pattern = f"%{pattern}%"
        stmt = (
            select(DocumentType.type_id, DocumentType.name, DocumentType.description)
            .where(
                or_(
                    DocumentType.name.ilike(sql_pattern),
                    DocumentType.description.ilike(sql_pattern),
                )
            )
            .order_by(DocumentType.type_id)
            .limit(50)
        )

        start_time = time.perf_counter()
        rows = [tuple(row) for row in session.execute(stmt).all()]
        elapsed_ms = (time.perf_counter() - start_time) * 1000

        return rows, f"[DocumentType] Знайдено {len(rows)} записів за {elapsed_ms:.2f} мс."
    except SQLAlchemyError as error:
        return [], f"[Помилка пошуку в DocumentType]: {error}"
    finally:
        session.close()


def search_documents(
    pattern: str, start_date: str | None = None, end_date: str | None = None
) -> tuple[list, str]:
    """Пошук у таблиці document за номером/назвою/змістом та опціональним діапазоном дат."""
    session = SessionLocal()
    try:
        sql_pattern = f"%{pattern}%"
        start_dt = _parse_date_bound(start_date, is_end=False)
        end_dt = _parse_date_bound(end_date, is_end=True)

        conditions = [
            or_(
                Document.doc_number.ilike(sql_pattern),
                Document.title.ilike(sql_pattern),
                Document.content.ilike(sql_pattern),
            )
        ]
        if start_dt is not None:
            conditions.append(Document.created_at >= start_dt)
        if end_dt is not None:
            conditions.append(Document.created_at <= end_dt)

        stmt = (
            select(
                Document.doc_id,
                Document.doc_number,
                Document.title,
                Document.created_at,
                User.full_name.label("author_name"),
                DocumentType.name.label("type_name"),
            )
            .join(User, Document.author_id == User.user_id)
            .join(DocumentType, Document.type_id == DocumentType.type_id)
            .where(*conditions)
            .order_by(Document.created_at.desc())
            .limit(50)
        )

        start_time = time.perf_counter()
        rows = [tuple(row) for row in session.execute(stmt).all()]
        elapsed_ms = (time.perf_counter() - start_time) * 1000

        return rows, f"[Document] Знайдено {len(rows)} записів за {elapsed_ms:.2f} мс."
    except ValueError as error:
        return [], f"[Помилка формату дати]: {error}"
    except SQLAlchemyError as error:
        return [], f"[Помилка пошуку в Document]: {error}"
    finally:
        session.close()


def search_signatures(pattern: str) -> tuple[list, str]:
    """Пошук у таблиці documentsignature за статусом або хешем підпису (ILIKE)."""
    session = SessionLocal()
    try:
        sql_pattern = f"%{pattern}%"
        stmt = (
            select(
                DocumentSignature.user_id,
                DocumentSignature.doc_id,
                DocumentSignature.signed_at,
                DocumentSignature.signature_hash,
                DocumentSignature.status,
            )
            .where(
                or_(
                    DocumentSignature.status.ilike(sql_pattern),
                    DocumentSignature.signature_hash.ilike(sql_pattern),
                )
            )
            .order_by(DocumentSignature.signed_at.desc())
            .limit(50)
        )

        start_time = time.perf_counter()
        rows = [tuple(row) for row in session.execute(stmt).all()]
        elapsed_ms = (time.perf_counter() - start_time) * 1000

        return rows, f"[DocumentSignature] Знайдено {len(rows)} записів за {elapsed_ms:.2f} мс."
    except SQLAlchemyError as error:
        return [], f"[Помилка пошуку в DocumentSignature]: {error}"
    finally:
        session.close()


def search_document_stats_by_author(min_docs_count: int) -> tuple[list, str]:
    """Агрегований запит: кількість документів по кожному автору (GROUP BY / HAVING)."""
    session = SessionLocal()
    try:
        doc_count_expr = func.count(Document.doc_id).label("doc_count")
        stmt = (
            select(
                User.user_id,
                User.full_name,
                User.tax_number,
                doc_count_expr,
            )
            .outerjoin(Document, User.user_id == Document.author_id)
            .group_by(User.user_id, User.full_name, User.tax_number)
            .having(func.count(Document.doc_id) >= min_docs_count)
            .order_by(doc_count_expr.desc())
        )

        start_time = time.perf_counter()
        rows = [tuple(row) for row in session.execute(stmt).all()]
        elapsed_ms = (time.perf_counter() - start_time) * 1000

        return rows, f"[Статистика авторів] Знайдено {len(rows)} рядків за {elapsed_ms:.2f} мс."
    except SQLAlchemyError as error:
        return [], f"[Помилка групування та пошуку]: {error}"
    finally:
        session.close()
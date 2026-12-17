from datetime import datetime
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from models.orm_models import Document, DocumentSignature, DocumentType, SessionLocal, User


def _is_foreign_key_error(err: IntegrityError) -> bool:
    orig = getattr(err, "orig", None)
    sqlstate = getattr(orig, "sqlstate", None)
    return sqlstate == "23503" or "ForeignKeyViolation" in type(orig).__name__


def _is_unique_error(err: IntegrityError) -> bool:
    orig = getattr(err, "orig", None)
    sqlstate = getattr(orig, "sqlstate", None)
    return sqlstate == "23505" or "UniqueViolation" in type(orig).__name__


# ==========================================
# 1. КЕРУВАННЯ КОРИСТУВАЧАМИ (Users)
# ==========================================

def get_all_users() -> tuple[list, str | None]:
    session = SessionLocal()
    try:
        stmt = select(User.user_id, User.full_name, User.tax_number, User.email).order_by(User.user_id)
        rows = [tuple(row) for row in session.execute(stmt).all()]
        return rows, None
    except SQLAlchemyError as e:
        return [], f"[Помилка читання користувачів]: {e}"
    finally:
        session.close()


def add_user(full_name: str, tax_number: str, email: str) -> str:
    session = SessionLocal()
    try:
        user = User(full_name=full_name, tax_number=tax_number, email=email)
        session.add(user)
        session.commit()
        return "[Успіх] Користувача успішно додано."
    except IntegrityError as e:
        session.rollback()
        if _is_unique_error(e):
            return "[Помилка цілісності]: Користувач із таким податковим номером або email вже існує."
        return f"[Помилка цілісності]: {e.orig}"
    except SQLAlchemyError as e:
        session.rollback()
        return f"[Помилка БД]: {e}"
    finally:
        session.close()


def update_user_email(user_id: int, new_email: str) -> str:
    session = SessionLocal()
    try:
        user = session.get(User, user_id)
        if user is None:
            return f"[!] Користувача з ID {user_id} не знайдено."
        user.email = new_email
        session.commit()
        return "[Успіх] Email користувача оновлено."
    except IntegrityError as e:
        session.rollback()
        if _is_unique_error(e):
            return "[Помилка цілісності]: Такий email вже використовується."
        return f"[Помилка оновлення]: {e.orig}"
    except SQLAlchemyError as e:
        session.rollback()
        return f"[Помилка оновлення]: {e}"
    finally:
        session.close()


def delete_user(user_id: int) -> str:
    session = SessionLocal()
    try:
        user = session.get(User, user_id)
        if user is None:
            return f"[!] Користувача з ID {user_id} не знайдено."
        session.delete(user)
        session.commit()
        return "[Успіх] Користувача видалено."
    except IntegrityError as e:
        session.rollback()
        if _is_foreign_key_error(e):
            return "[Помилка обмеження (RESTRICT)]: Неможливо видалити користувача, оскільки на нього існують посилання в інших таблицях (документи або підписи)."
        return f"[Помилка видалення]: {e.orig}"
    except SQLAlchemyError as e:
        session.rollback()
        return f"[Помилка видалення]: {e}"
    finally:
        session.close()


# ==========================================
# 2. КЕРУВАННЯ ТИПАМИ ДОКУМЕНТІВ (DocumentType)
# ==========================================

def get_all_document_types() -> tuple[list, str | None]:
    session = SessionLocal()
    try:
        stmt = select(DocumentType.type_id, DocumentType.name, DocumentType.description).order_by(
            DocumentType.type_id
        )
        rows = [tuple(row) for row in session.execute(stmt).all()]
        return rows, None
    except SQLAlchemyError as e:
        return [], f"[Помилка]: {e}"
    finally:
        session.close()


def add_document_type(name: str, description: str) -> str:
    session = SessionLocal()
    try:
        doc_type = DocumentType(name=name, description=description)
        session.add(doc_type)
        session.commit()
        return "[Успіх] Тип документа додано."
    except IntegrityError as e:
        session.rollback()
        if _is_unique_error(e):
            return "[Помилка цілісності]: Тип документа з такою назвою вже існує."
        return f"[Помилка]: {e.orig}"
    except SQLAlchemyError as e:
        session.rollback()
        return f"[Помилка]: {e}"
    finally:
        session.close()


def delete_document_type(type_id: int) -> str:
    session = SessionLocal()
    try:
        doc_type = session.get(DocumentType, type_id)
        if doc_type is None:
            return f"[!] Тип документа з ID {type_id} не знайдено."
        session.delete(doc_type)
        session.commit()
        return "[Успіх] Тип документа видалено."
    except IntegrityError as e:
        session.rollback()
        if _is_foreign_key_error(e):
            return "[Помилка обмеження (RESTRICT)]: Неможливо видалити тип документа, оскільки до нього прив'язані існуючі документи."
        return f"[Помилка]: {e.orig}"
    except SQLAlchemyError as e:
        session.rollback()
        return f"[Помилка]: {e}"
    finally:
        session.close()


# ==========================================
# 3. КЕРУВАННЯ ДОКУМЕНТАМИ (Document)
# ==========================================

def get_all_documents() -> tuple[list, str | None]:
    session = SessionLocal()
    try:
        stmt = select(
            Document.doc_id,
            Document.doc_number,
            Document.title,
            Document.created_at,
            Document.author_id,
            Document.type_id,
        ).order_by(Document.doc_id)
        rows = [tuple(row) for row in session.execute(stmt).all()]
        return rows, None
    except SQLAlchemyError as e:
        return [], f"[Помилка]: {e}"
    finally:
        session.close()


def add_document(doc_number: str, title: str, content: str, author_id: int, type_id: int) -> str:
    session = SessionLocal()
    try:
        doc = Document(
            doc_number=doc_number,
            title=title,
            content=content,
            created_at=datetime.now(),
            author_id=author_id,
            type_id=type_id,
        )
        session.add(doc)
        session.commit()
        return "[Успіх] Документ успішно створено."
    except IntegrityError as e:
        session.rollback()
        if _is_foreign_key_error(e):
            return "[Помилка зв'язку]: Вказаний author_id або type_id не існує в базі даних."
        if _is_unique_error(e):
            return "[Помилка цілісності]: Документ із таким номером вже існує."
        return f"[Помилка БД]: {e.orig}"
    except SQLAlchemyError as e:
        session.rollback()
        return f"[Помилка БД]: {e}"
    finally:
        session.close()


def delete_document(doc_id: int) -> str:
    session = SessionLocal()
    try:
        doc = session.get(Document, doc_id)
        if doc is None:
            return f"[!] Документ з ID {doc_id} не знайдено."
        session.delete(doc)
        session.commit()
        return "[Успіх] Документ видалено."
    except IntegrityError as e:
        session.rollback()
        if _is_foreign_key_error(e):
            return "[Помилка обмеження (RESTRICT)]: Неможливо видалити документ, оскільки на нього існують посилання (підписи у проміжній таблиці)."
        return f"[Помилка]: {e.orig}"
    except SQLAlchemyError as e:
        session.rollback()
        return f"[Помилка]: {e}"
    finally:
        session.close()


# ==========================================
# 4. КЕРУВАННЯ ПІДПИСАМИ (DocumentSignature)
# ==========================================

def get_all_signatures() -> tuple[list, str | None]:
    session = SessionLocal()
    try:
        stmt = select(
            DocumentSignature.user_id,
            DocumentSignature.doc_id,
            DocumentSignature.signed_at,
            DocumentSignature.signature_hash,
            DocumentSignature.status,
        )
        rows = [tuple(row) for row in session.execute(stmt).all()]
        return rows, None
    except SQLAlchemyError as e:
        return [], f"[Помилка]: {e}"
    finally:
        session.close()


def add_signature(user_id: int, doc_id: int, signature_hash: str, status: str) -> str:
    session = SessionLocal()
    try:
        sig = DocumentSignature(
            user_id=user_id,
            doc_id=doc_id,
            signed_at=datetime.now(),
            signature_hash=signature_hash,
            status=status,
        )
        session.add(sig)
        session.commit()
        return "[Успіх] Підпис успішно додано."
    except IntegrityError as e:
        session.rollback()
        if _is_foreign_key_error(e):
            return "[Помилка зв'язку]: Вказаний користувач (user_id) або документ (doc_id) не існує."
        if _is_unique_error(e):
            return "[Помилка цілісності]: Цей користувач вже підписав цей документ."
        return f"[Помилка БД]: {e.orig}"
    except SQLAlchemyError as e:
        session.rollback()
        return f"[Помилка БД]: {e}"
    finally:
        session.close()


def delete_signature(user_id: int, doc_id: int) -> str:
    session = SessionLocal()
    try:
        sig = session.get(DocumentSignature, (user_id, doc_id))
        if sig is None:
            return "[!] Підпис для вказаного користувача та документа не знайдено."
        session.delete(sig)
        session.commit()
        return "[Успіх] Підпис видалено."
    except SQLAlchemyError as e:
        session.rollback()
        return f"[Помилка]: {e}"
    finally:
        session.close()
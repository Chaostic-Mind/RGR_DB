import os
from datetime import datetime
from typing import List, Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, URL, create_engine, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

import config  # гарантує виконання load_dotenv() із config/__init__.py[cite: 13]

def get_database_url() -> URL | str:
    url = os.getenv("DATABASE_URL")
    if url:
        return url
    return URL.create(
        drivername="postgresql+psycopg",
        username=config.DB_USER,
        password=config.DB_PASSWORD,
        host=config.DB_HOST,
        port=int(config.DB_PORT),
        database=config.DB_NAME,
    )

engine = create_engine(get_database_url(), pool_pre_ping=True, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    tax_number: Mapped[str] = mapped_column(String(10), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(100), nullable=False)

    authored_documents: Mapped[List["Document"]] = relationship(
        back_populates="author",
        cascade="save-update",
    )
    signatures: Mapped[List["DocumentSignature"]] = relationship(
        back_populates="user",
        cascade="save-update",
    )
    signed_documents: Mapped[List["Document"]] = relationship(
        secondary="documentsignature",
        viewonly=True,
    )

class DocumentType(Base):
    __tablename__ = "documenttype"

    type_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    documents: Mapped[List["Document"]] = relationship(
        back_populates="doc_type",
        cascade="save-update",
    )

class Document(Base):
    __tablename__ = "document"

    doc_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    doc_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=False),
        server_default=func.now(),
        nullable=True,
    )
    author_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.user_id"),
        nullable=True,
    )
    type_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("documenttype.type_id"),
        nullable=True,
    )

    author: Mapped[Optional["User"]] = relationship(back_populates="authored_documents")
    doc_type: Mapped[Optional["DocumentType"]] = relationship(back_populates="documents")
    signatures: Mapped[List["DocumentSignature"]] = relationship(
        back_populates="document",
        cascade="save-update",
    )
    signers: Mapped[List["User"]] = relationship(
        secondary="documentsignature",
        viewonly=True,
    )

class DocumentSignature(Base):
    __tablename__ = "documentsignature"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), primary_key=True)
    doc_id: Mapped[int] = mapped_column(ForeignKey("document.doc_id"), primary_key=True)
    signed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=False),
        server_default=func.now(),
        nullable=True,
    )
    signature_hash: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    status: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    user: Mapped["User"] = relationship(back_populates="signatures")
    document: Mapped["Document"] = relationship(back_populates="signatures")
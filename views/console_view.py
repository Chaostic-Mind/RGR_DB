def show_message(message: str):
    """Виводить текстове повідомлення користувачу."""
    print(message)

def print_main_menu() -> str:
    """Головне меню застосунку."""
    print("\n" + "=" * 55)
    print("      СУБД POSTGRESQL - КОНСОЛЬНИЙ КЛІЄНТ (MVC)      ")
    print("=" * 55)
    print("1. Керування користувачами (Users)")
    print("2. Керування типами документів (DocumentType)")
    print("3. Керування документами (Document)")
    print("4. Керування підписами (DocumentSignature)")
    print("5. Генерація тестових даних (generate_series)")
    print("6. Параметризовані пошукові запити")
    print("0. Вихід з програми")
    print("=" * 55)
    return input("Оберіть пункт меню (0-6): ").strip()

def print_entity_crud_menu(entity_name: str) -> str:
    """Універсальне меню CRUD для будь-якої таблиці."""
    print(f"\n--- КЕРУВАННЯ: {entity_name} ---")
    print("1. Переглянути всі записи")
    print("2. Додати новий запис")
    print("3. Оновити запис / змінити дані")
    print("4. Видалити запис (з перевіркою RESTRICT)")
    print("0. Назад до головного меню")
    return input("Оберіть операцію (0-4): ").strip()

def print_search_menu() -> str:
    """Меню вибору таблиці для пошуку."""
    print("\n--- ПОШУК ПО ТАБЛИЦЯХ ---")
    print("1. Users (ПІБ, ІПН або email)")
    print("2. DocumentType (назва або опис)")
    print("3. Document (номер, назва, зміст + опціонально дати)")
    print("4. DocumentSignature (статус або хеш підпису)")
    print("5. Статистика документів за автором (GROUP BY / HAVING)")
    print("0. Назад до головного меню")
    return input("Оберіть таблицю/запит (0-5): ").strip()

def print_generation_menu() -> str:
    """Меню вибору таблиці для генерації тестових даних."""
    print("\n--- ГЕНЕРАЦІЯ ТЕСТОВИХ ДАНИХ ---")
    print("1. Users (Користувачі)")
    print("2. DocumentType (Типи документів)")
    print("3. Document (Документи)")
    print("4. DocumentSignature (Підписи документів)")
    print("5. Усі таблиці одразу (за вказаною кількістю)")
    print("0. Назад до головного меню")
    return input("Оберіть варіант (0-5): ").strip()

# --- Форми введення даних (UI prompts) ---

def prompt_user_create() -> tuple[str, str, str]:
    full_name = input("Введіть ПІБ користувача: ").strip()
    tax_number = input("Введіть податковий номер (10 цифр): ").strip()
    email = input("Введіть email: ").strip()
    return full_name, tax_number, email

def prompt_generation_count(target_label: str = "") -> str:
    if target_label:
        return input(f"Введіть кількість записів для [{target_label}]: ").strip()
    return input("Введіть кількість записів для генерації: ").strip()

def prompt_user_id(action_label: str) -> str:
    return input(f"Введіть ID користувача для {action_label}: ").strip()

def prompt_new_email() -> str:
    return input("Введіть новий email: ").strip()

def prompt_doc_type_create() -> tuple[str, str]:
    name = input("Введіть назву типу документа: ").strip()
    description = input("Введіть опис: ").strip()
    return name, description

def prompt_doc_type_id_delete() -> str:
    return input("Введіть ID типу документа для видалення: ").strip()

def prompt_document_create() -> tuple[str, str, str, str, str]:
    doc_number = input("Введіть номер документа: ").strip()
    title = input("Введіть назву документа: ").strip()
    content = input("Введіть зміст документа: ").strip()
    author_id = input("Введіть ID автора (user_id): ").strip()
    type_id = input("Введіть ID типу документа (type_id): ").strip()
    return doc_number, title, content, author_id, type_id

def prompt_document_id_delete() -> str:
    return input("Введіть ID документа для видалення: ").strip()

def prompt_signature_create() -> tuple[str, str, str, str]:
    user_id = input("Введіть ID користувача (user_id): ").strip()
    doc_id = input("Введіть ID документа (doc_id): ").strip()
    signature_hash = input("Введіть хеш підпису: ").strip()
    status = input("Введіть статус (напр., Підписано): ").strip()
    return user_id, doc_id, signature_hash, status

def prompt_signature_delete() -> tuple[str, str]:
    user_id = input("Введіть ID користувача: ").strip()
    doc_id = input("Введіть ID документа: ").strip()
    return user_id, doc_id

def prompt_generation_header_and_count() -> str:
    print("\n--- ГЕНЕРАЦІЯ ТЕСТОВИХ ДАНИХ ---")
    return input("Введіть кількість записів для генерації: ").strip()

def prompt_date_range() -> tuple[str, str]:
    start_date = input("Введіть початкову дату (YYYY-MM-DD): ").strip()
    end_date = input("Введіть кінцеву дату (YYYY-MM-DD): ").strip()
    return start_date, end_date

def prompt_name_pattern() -> str:
    return input("Введіть шаблон для пошуку в ПІБ (ILIKE): ").strip()

def prompt_min_docs() -> str:
    return input("Мінімальна кількість документів автора (HAVING): ").strip()

def prompt_doc_type_filter() -> str:
    return input("Введіть ID типу документа для фільтрації (або Enter для всіх): ").strip()

def prompt_search_pattern(target_label: str) -> str:
    return input(f"Введіть текст для пошуку в [{target_label}] (Enter — показати перші 50): ").strip()

def prompt_optional_date_range() -> tuple[str | None, str | None]:
    start_date = input("Початкова дата (YYYY-MM-DD, або Enter щоб пропустити): ").strip() or None
    end_date = input("Кінцева дата (YYYY-MM-DD, або Enter щоб пропустити): ").strip() or None
    return start_date, end_date

def display_table(headers, rows, max_col_width=30):
    """
    Форматоване виведення результатів у вигляді таблиці з автовирівнюванням
    та обрізанням довгих рядків. Не потребує сторонніх бібліотек.
    """
    if not rows:
        print("\n[!] Дані за вказаним запитом відсутні.")
        return

    processed_rows = []
    for row in rows:
        new_row = []
        for val in row:
            val_str = str(val if val is not None else "")
            if len(val_str) > max_col_width:
                val_str = val_str[:max_col_width - 3] + "..."
            new_row.append(val_str)
        processed_rows.append(new_row)

    col_widths = [len(h) for h in headers]
    for row in processed_rows:
        for i, val in enumerate(row):
            col_widths[i] = max(col_widths[i], len(val))

    header_line = " | ".join(h.ljust(col_widths[i]) for i, h in enumerate(headers))
    separator_line = "-+-".join("-" * w for w in col_widths)

    print("\n" + header_line)
    print(separator_line)

    for row in processed_rows:
        row_line = " | ".join(val.ljust(col_widths[i]) for i, val in enumerate(row))
        print(row_line)

    print("-" * len(separator_line))
    print(f"Усього записів: {len(rows)}")
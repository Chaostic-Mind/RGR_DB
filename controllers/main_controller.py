from views import console_view
#import models.crud_model as crud_model
#import models.generator_model as generator_model
#import models.search_model as search_model

import models.crud_orm_model as crud_model
import models.generator_model as generator_model
import models.search_orm_model as search_model

def handle_users():
    """CRUD для таблиці Users."""
    while True:
        choice = console_view.print_entity_crud_menu("Users (Користувачі)")
        match choice:
            case "1":
                data, err = crud_model.get_all_users()
                if err:
                    console_view.show_message(err)
                else:
                    console_view.display_table(["ID", "ПІБ", "Податковий номер", "Email"], data)
            case "2":
                full_name, tax_number, email = console_view.prompt_user_create()
                msg = crud_model.add_user(full_name, tax_number, email)
                console_view.show_message(msg)
            case "3":
                try:
                    user_id = int(console_view.prompt_user_id("оновлення email"))
                    new_email = console_view.prompt_new_email()
                    msg = crud_model.update_user_email(user_id, new_email)
                    console_view.show_message(msg)
                except ValueError:
                    console_view.show_message("[Помилка]: Некоректний ID.")
            case "4":
                try:
                    user_id = int(console_view.prompt_user_id("видалення"))
                    msg = crud_model.delete_user(user_id)
                    console_view.show_message(msg)
                except ValueError:
                    console_view.show_message("[Помилка]: Некоректний ID.")
            case "0":
                break
            case _:
                console_view.show_message("\n[!] Невірний вибір. Спробуйте ще раз.")


def handle_document_types():
    """CRUD для таблиці DocumentType."""
    while True:
        choice = console_view.print_entity_crud_menu("DocumentType (Типи документів)")
        match choice:
            case "1":
                data, err = crud_model.get_all_document_types()
                if err:
                    console_view.show_message(err)
                else:
                    console_view.display_table(["Type ID", "Назва типу", "Опис"], data)
            case "2":
                name, description = console_view.prompt_doc_type_create()
                msg = crud_model.add_document_type(name, description)
                console_view.show_message(msg)
            case "3":
                console_view.show_message(
                    "[!] Редагування типів документів не передбачено. Скористайтеся видаленням або додаванням."
                )
            case "4":
                try:
                    type_id = int(console_view.prompt_doc_type_id_delete())
                    msg = crud_model.delete_document_type(type_id)
                    console_view.show_message(msg)
                except ValueError:
                    console_view.show_message("[Помилка]: Некоректний ID.")
            case "0":
                break
            case _:
                console_view.show_message("\n[!] Невірний вибір. Спробуйте ще раз.")


def handle_documents():
    """CRUD для таблиці Document."""
    while True:
        choice = console_view.print_entity_crud_menu("Document (Документи)")
        match choice:
            case "1":
                data, err = crud_model.get_all_documents()
                if err:
                    console_view.show_message(err)
                else:
                    console_view.display_table(
                        ["Doc ID", "Номер", "Назва", "Дата створення", "Author ID", "Type ID"], data
                    )
            case "2":
                doc_number, title, content, raw_author_id, raw_type_id = console_view.prompt_document_create()
                try:
                    author_id = int(raw_author_id)
                    type_id = int(raw_type_id)
                    msg = crud_model.add_document(doc_number, title, content, author_id, type_id)
                    console_view.show_message(msg)
                except ValueError:
                    console_view.show_message("[Помилка]: ID автора та типу мають бути числами.")
            case "3":
                console_view.show_message(
                    "[!] Редагування документів можна реалізувати за аналогією. Наразі доступні перегляд, додавання та видалення."
                )
            case "4":
                try:
                    doc_id = int(console_view.prompt_document_id_delete())
                    msg = crud_model.delete_document(doc_id)
                    console_view.show_message(msg)
                except ValueError:
                    console_view.show_message("[Помилка]: Некоректний ID.")
            case "0":
                break
            case _:
                console_view.show_message("\n[!] Невірний вибір. Спробуйте ще раз.")


def handle_signatures():
    """CRUD для проміжної таблиці DocumentSignature (Підписи)."""
    while True:
        choice = console_view.print_entity_crud_menu("DocumentSignature (Підписи документів)")
        match choice:
            case "1":
                data, err = crud_model.get_all_signatures()
                if err:
                    console_view.show_message(err)
                else:
                    console_view.display_table(
                        ["User ID", "Doc ID", "Дата підпису", "Хеш підпису", "Статус"], data
                    )
            case "2":
                raw_user_id, raw_doc_id, signature_hash, status = console_view.prompt_signature_create()
                try:
                    user_id = int(raw_user_id)
                    doc_id = int(raw_doc_id)
                    msg = crud_model.add_signature(user_id, doc_id, signature_hash, status)
                    console_view.show_message(msg)
                except ValueError:
                    console_view.show_message("[Помилка]: ID мають бути цілими числами.")
            case "3":
                console_view.show_message(
                    "[!] Редагування підписів не передбачено. Доступні додавання та видалення."
                )
            case "4":
                raw_user_id, raw_doc_id = console_view.prompt_signature_delete()
                try:
                    user_id = int(raw_user_id)
                    doc_id = int(raw_doc_id)
                    msg = crud_model.delete_signature(user_id, doc_id)
                    console_view.show_message(msg)
                except ValueError:
                    console_view.show_message("[Помилка]: Некоректні ID.")
            case "0":
                break
            case _:
                console_view.show_message("\n[!] Невірний вибір. Спробуйте ще раз.")

def handle_generation():
    """Генерація тестових даних для окремої таблиці або всіх одразу."""
    targets = {
        "1": ("users", "Users"),
        "2": ("doc_types", "DocumentType"),
        "3": ("documents", "Document"),
        "4": ("signatures", "DocumentSignature"),
        "5": ("all", "Усі таблиці"),
    }

    while True:
        choice = console_view.print_generation_menu()
        if choice == "0":
            break

        if choice not in targets:
            console_view.show_message("\n[!] Невірний вибір. Спробуйте ще раз.")
            continue

        target_key, target_label = targets[choice]
        raw_count = console_view.prompt_generation_count(target_label)
        try:
            count = int(raw_count)
            if count <= 0:
                console_view.show_message("[!] Кількість має бути більше 0.")
                continue
            console_view.show_message(f"[*] Генерація ({count}) для: {target_label}...")
            msg = generator_model.generate_for_target(target_key, count)
            console_view.show_message(msg)
        except ValueError:
            console_view.show_message("[Помилка]: Введіть ціле число.")

def handle_search():
    """Пошук у вибраній таблиці."""
    while True:
        choice = console_view.print_search_menu()
        match choice:
            case "1":
                pattern = console_view.prompt_search_pattern("Users")
                results, info = search_model.search_users(pattern)
                console_view.show_message(info)
                console_view.display_table(["ID", "ПІБ", "ІПН", "Email"], results)
            case "2":
                pattern = console_view.prompt_search_pattern("DocumentType")
                results, info = search_model.search_document_types(pattern)
                console_view.show_message(info)
                console_view.display_table(["Type ID", "Назва типу", "Опис"], results)
            case "3":
                pattern = console_view.prompt_search_pattern("Document")
                start_date, end_date = console_view.prompt_optional_date_range()
                results, info = search_model.search_documents(pattern, start_date, end_date)
                console_view.show_message(info)
                console_view.display_table(
                    ["Doc ID", "Номер", "Назва", "Дата створення", "Автор", "Тип"], results
                )
            case "4":
                pattern = console_view.prompt_search_pattern("DocumentSignature")
                results, info = search_model.search_signatures(pattern)
                console_view.show_message(info)
                console_view.display_table(
                    ["User ID", "Doc ID", "Дата підпису", "Хеш підпису", "Статус"], results
                )
            case "5":
                raw_min_docs = console_view.prompt_min_docs()
                try:
                    min_docs = int(raw_min_docs)
                    results, info = search_model.search_document_stats_by_author(min_docs)
                    console_view.show_message(info)
                    console_view.display_table(
                        ["User ID", "ПІБ", "ІПН", "Кількість документів"], results
                    )
                except ValueError:
                    console_view.show_message("[Помилка]: Некоректне значення кількості.")
            case "0":
                break
            case _:
                console_view.show_message("\n[!] Невірний вибір. Спробуйте ще раз.")

def run_app():
    """Головний цикл роботи застосунку."""
    while True:
        choice = console_view.print_main_menu()
        match choice:
            case "1":
                handle_users()
            case "2":
                handle_document_types()
            case "3":
                handle_documents()
            case "4":
                handle_signatures()
            case "5":
                handle_generation()
            case "6":
                handle_search()
            case "0":
                console_view.show_message("\nРоботу програми завершено. До побачення!")
                break
            case _:
                console_view.show_message("\n[!] Невірний вибір. Спробуйте ще раз.")
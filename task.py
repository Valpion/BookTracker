import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime


class BookTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Book Tracker - Трекер прочитанных книг")
        self.root.geometry("900x600")

        # Файл для сохранения данных
        self.data_file = "books.json"

        # Список книг
        self.books = []

        # Загрузка сохраненных данных
        self.load_data()

        # Создание интерфейса
        self.create_input_form()
        self.create_filter_section()
        self.create_books_table()
        self.create_status_bar()

        # Обновление таблицы
        self.refresh_table()

    def create_input_form(self):
        """Создание формы для ввода данных книги"""
        input_frame = tk.LabelFrame(self.root, text="Добавить новую книгу", padx=10, pady=10)
        input_frame.pack(fill=tk.X, padx=10, pady=5)

        # Поля ввода
        labels = ["Название книги:", "Автор:", "Жанр:", "Количество страниц:"]
        self.entries = {}

        for i, label in enumerate(labels):
            tk.Label(input_frame, text=label).grid(row=i, column=0, sticky=tk.W, padx=5, pady=5)
            entry = tk.Entry(input_frame, width=40)
            entry.grid(row=i, column=1, padx=5, pady=5)
            self.entries[label] = entry

        # Кнопка добавления
        add_btn = tk.Button(input_frame, text="Добавить книгу", command=self.add_book,
                            bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
        add_btn.grid(row=4, column=0, columnspan=2, pady=10)

        # Очистка полей
        clear_btn = tk.Button(input_frame, text="Очистить поля", command=self.clear_fields,
                              bg="#f44336", fg="white")
        clear_btn.grid(row=4, column=1, sticky=tk.E, padx=5)

    def create_filter_section(self):
        """Создание секции фильтрации"""
        filter_frame = tk.LabelFrame(self.root, text="Фильтрация книг", padx=10, pady=10)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)

        # Фильтр по жанру
        tk.Label(filter_frame, text="Жанр:").grid(row=0, column=0, padx=5, pady=5)
        self.genre_filter = ttk.Combobox(filter_frame, width=30)
        self.genre_filter.grid(row=0, column=1, padx=5, pady=5)
        self.genre_filter.bind('<<ComboboxSelected>>', lambda e: self.apply_filters())

        # Кнопка сброса фильтра жанра
        reset_genre_btn = tk.Button(filter_frame, text="×", width=3,
                                    command=self.reset_genre_filter)
        reset_genre_btn.grid(row=0, column=2, padx=2)

        # Фильтр по страницам
        tk.Label(filter_frame, text="Количество страниц:").grid(row=1, column=0, padx=5, pady=5)

        self.page_filter_var = tk.StringVar(value="all")
        tk.Radiobutton(filter_frame, text="Все", variable=self.page_filter_var,
                       value="all", command=self.apply_filters).grid(row=1, column=1, sticky=tk.W)
        tk.Radiobutton(filter_frame, text="Больше 200", variable=self.page_filter_var,
                       value="gt200", command=self.apply_filters).grid(row=1, column=1, padx=(100, 0))

        # Кнопка применения фильтров
        apply_btn = tk.Button(filter_frame, text="Применить фильтры",
                              command=self.apply_filters, bg="#2196F3", fg="white")
        apply_btn.grid(row=2, column=0, columnspan=2, pady=10)

    def create_books_table(self):
        """Создание таблицы для отображения книг"""
        # Фрейм для таблицы и скролла
        table_frame = tk.Frame(self.root)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Создание Treeview
        columns = ("Название", "Автор", "Жанр", "Страницы", "Дата добавления")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)

        # Настройка заголовков
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)

        # Настройка ширины столбцов
        self.tree.column("Название", width=200)
        self.tree.column("Дата добавления", width=120)

        # Добавление скролла
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Размещение
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Контекстное меню
        self.create_context_menu()

        # Двойной клик для редактирования
        self.tree.bind("<Double-1>", self.edit_book)

    def create_context_menu(self):
        """Создание контекстного меню для таблицы"""
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="Редактировать", command=self.edit_book)
        self.context_menu.add_command(label="Удалить", command=self.delete_book)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Детали", command=self.show_details)

        self.tree.bind("<Button-3>", self.show_context_menu)

    def create_status_bar(self):
        """Создание строки статуса"""
        self.status_bar = tk.Label(self.root, text="Готово", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def add_book(self):
        """Добавление новой книги"""
        # Получение данных из полей
        title = self.entries["Название книги:"].get().strip()
        author = self.entries["Автор:"].get().strip()
        genre = self.entries["Жанр:"].get().strip()
        pages_str = self.entries["Количество страниц:"].get().strip()

        # Валидация данных
        if not title:
            messagebox.showwarning("Ошибка", "Поле 'Название книги' не может быть пустым!")
            return

        if not author:
            messagebox.showwarning("Ошибка", "Поле 'Автор' не может быть пустым!")
            return

        if not genre:
            messagebox.showwarning("Ошибка", "Поле 'Жанр' не может быть пустым!")
            return

        if not pages_str:
            messagebox.showwarning("Ошибка", "Поле 'Количество страниц' не может быть пустым!")
            return

        try:
            pages = int(pages_str)
            if pages <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Ошибка", "Количество страниц должно быть положительным числом!")
            return

        # Создание записи о книге
        book = {
            "id": len(self.books) + 1,
            "title": title,
            "author": author,
            "genre": genre,
            "pages": pages,
            "date_added": datetime.now().strftime("%Y-%m-%d %H:%M")
        }

        self.books.append(book)
        self.save_data()
        self.refresh_table()
        self.update_genre_filter()
        self.clear_fields()

        self.update_status(f"Книга '{title}' добавлена!")

    def delete_book(self):
        """Удаление выбранной книги"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Информация", "Выберите книгу для удаления")
            return

        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить эту книгу?"):
            item = self.tree.item(selected[0])
            title = item['values'][0]

            # Поиск и удаление книги
            for book in self.books:
                if book['title'] == title:
                    self.books.remove(book)
                    break

            self.save_data()
            self.refresh_table()
            self.update_genre_filter()
            self.update_status(f"Книга '{title}' удалена!")

    def edit_book(self, event=None):
        """Редактирование выбранной книги"""
        selected = self.tree.selection()
        if not selected:
            return

        item = self.tree.item(selected[0])
        old_title = item['values'][0]

        # Поиск книги
        book_to_edit = None
        for book in self.books:
            if book['title'] == old_title:
                book_to_edit = book
                break

        if book_to_edit:
            self.open_edit_dialog(book_to_edit)

    def open_edit_dialog(self, book):
        """Открытие диалогового окна для редактирования"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Редактирование книги")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()

        # Поля для редактирования
        labels = ["Название книги:", "Автор:", "Жанр:", "Количество страниц:"]
        entries = {}

        for i, label in enumerate(labels):
            tk.Label(dialog, text=label).grid(row=i, column=0, padx=10, pady=5, sticky=tk.W)
            entry = tk.Entry(dialog, width=30)
            entry.grid(row=i, column=1, padx=10, pady=5)

            # Заполнение текущими значениями
            if label == "Название книги:":
                entry.insert(0, book['title'])
            elif label == "Автор:":
                entry.insert(0, book['author'])
            elif label == "Жанр:":
                entry.insert(0, book['genre'])
            elif label == "Количество страниц:":
                entry.insert(0, str(book['pages']))

            entries[label] = entry

        def save_changes():
            # Валидация
            new_title = entries["Название книги:"].get().strip()
            new_author = entries["Автор:"].get().strip()
            new_genre = entries["Жанр:"].get().strip()
            new_pages_str = entries["Количество страниц:"].get().strip()

            if not all([new_title, new_author, new_genre, new_pages_str]):
                messagebox.showwarning("Ошибка", "Все поля должны быть заполнены!")
                return

            try:
                new_pages = int(new_pages_str)
                if new_pages <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Ошибка", "Количество страниц должно быть положительным числом!")
                return

            # Обновление книги
            book['title'] = new_title
            book['author'] = new_author
            book['genre'] = new_genre
            book['pages'] = new_pages

            self.save_data()
            self.refresh_table()
            self.update_genre_filter()
            dialog.destroy()
            self.update_status(f"Книга '{new_title}' обновлена!")

        tk.Button(dialog, text="Сохранить", command=save_changes,
                  bg="#4CAF50", fg="white").grid(row=4, column=0, columnspan=2, pady=20)

    def show_details(self):
        """Показ детальной информации о книге"""
        selected = self.tree.selection()
        if not selected:
            return

        item = self.tree.item(selected[0])
        details = f"""
        Название: {item['values'][0]}
        Автор: {item['values'][1]}
        Жанр: {item['values'][2]}
        Страниц: {item['values'][3]}
        Дата добавления: {item['values'][4]}
        """

        messagebox.showinfo("Детали книги", details.strip())

    def apply_filters(self):
        """Применение фильтров"""
        self.refresh_table()

    def refresh_table(self):
        """Обновление таблицы с учетом фильтров"""
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Применение фильтров
        filtered_books = self.books.copy()

        # Фильтр по жанру
        selected_genre = self.genre_filter.get()
        if selected_genre and selected_genre != "Все жанры":
            filtered_books = [b for b in filtered_books if b['genre'] == selected_genre]

        # Фильтр по страницам
        page_filter = self.page_filter_var.get()
        if page_filter == "gt200":
            filtered_books = [b for b in filtered_books if b['pages'] > 200]

        # Заполнение таблицы
        for book in filtered_books:
            self.tree.insert("", tk.END, values=(
                book['title'],
                book['author'],
                book['genre'],
                book['pages'],
                book['date_added']
            ))

        self.update_status(f"Показано {len(filtered_books)} из {len(self.books)} книг")

    def update_genre_filter(self):
        """Обновление списка жанров в фильтре"""
        genres = sorted(set(book['genre'] for book in self.books))
        self.genre_filter['values'] = ["Все жанры"] + genres
        if not self.genre_filter.get():
            self.genre_filter.set("Все жанры")

    def reset_genre_filter(self):
        """Сброс фильтра по жанру"""
        self.genre_filter.set("Все жанры")
        self.apply_filters()

    def clear_fields(self):
        """Очистка полей ввода"""
        for entry in self.entries.values():
            entry.delete(0, tk.END)

    def show_context_menu(self, event):
        """Показ контекстного меню"""
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)

    def save_data(self):
        """Сохранение данных в JSON файл"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.books, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {str(e)}")

    def load_data(self):
        """Загрузка данных из JSON файла"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.books = json.load(f)
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {str(e)}")
                self.books = []
        else:
            self.books = []

    def update_status(self, message):
        """Обновление строки статуса"""
        self.status_bar.config(text=message)
        self.root.after(3000, lambda: self.status_bar.config(text="Готово"))


def main():
    root = tk.Tk()
    app = BookTracker(root)
    root.mainloop()


if __name__ == "__main__":
    main()
import json
import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

class WeatherDiary:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary - Дневник погоды")
        self.root.geometry("800x600")

        self.entries = []  # Список записей
        self.filename = "weather_data.json"

        # Загрузка данных при старте
        self.load_from_file(self.filename)

        # Создание интерфейса
        self.create_input_frame()
        self.create_filter_frame()
        self.create_entries_tree()
        self.create_button_frame()

        # Обновление отображения
        self.refresh_display()

    def create_input_frame(self):
        """Фрейм для ввода новой записи"""
        input_frame = tk.LabelFrame(self.root, text="Добавить новую запись", padx=10, pady=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        # Дата
        tk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.date_entry = tk.Entry(input_frame, width=20)
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        # Температура
        tk.Label(input_frame, text="Температура (°C):").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.temp_entry = tk.Entry(input_frame, width=20)
        self.temp_entry.grid(row=1, column=1, padx=5, pady=5)

        # Описание погоды
        tk.Label(input_frame, text="Описание погоды:").grid(row=2, column=0, sticky="e", padx=5, pady=5)
        self.desc_entry = tk.Entry(input_frame, width=40)
        self.desc_entry.grid(row=2, column=1, padx=5, pady=5)

        # Осадки (да/нет)
        tk.Label(input_frame, text="Осадки:").grid(row=3, column=0, sticky="e", padx=5, pady=5)
        self.precipitation_var = tk.BooleanVar()
        tk.Radiobutton(input_frame, text="Да", variable=self.precipitation_var, value=True).grid(row=3, column=1, sticky="w")
        tk.Radiobutton(input_frame, text="Нет", variable=self.precipitation_var, value=False).grid(row=3, column=1, padx=50)

        # Кнопка добавления
        self.add_button = tk.Button(input_frame, text="Добавить запись", command=self.add_entry, bg="lightgreen")
        self.add_button.grid(row=4, column=0, columnspan=2, pady=10)

    def create_filter_frame(self):
        """Фрейм для фильтрации"""
        filter_frame = tk.LabelFrame(self.root, text="Фильтрация записей", padx=10, pady=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        # Фильтр по дате
        tk.Label(filter_frame, text="Фильтр по дате (ГГГГ-ММ-ДД):").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.filter_date_entry = tk.Entry(filter_frame, width=20)
        self.filter_date_entry.grid(row=0, column=1, padx=5, pady=5)
        self.filter_date_button = tk.Button(filter_frame, text="Применить", command=self.apply_filter, width=10)
        self.filter_date_button.grid(row=0, column=2, padx=5)

        # Фильтр по температуре
        tk.Label(filter_frame, text="Температура выше (°C):").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.filter_temp_entry = tk.Entry(filter_frame, width=20)
        self.filter_temp_entry.grid(row=1, column=1, padx=5, pady=5)
        self.filter_temp_button = tk.Button(filter_frame, text="Применить", command=self.apply_filter, width=10)
        self.filter_temp_button.grid(row=1, column=2, padx=5)

        # Кнопка сброса фильтра
        self.reset_filter_button = tk.Button(filter_frame, text="Сбросить фильтр", command=self.reset_filter, bg="lightyellow")
        self.reset_filter_button.grid(row=2, column=0, columnspan=3, pady=5)

    def create_entries_tree(self):
        """Таблица для отображения записей"""
        tree_frame = tk.Frame(self.root)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Создание таблицы
        columns = ("date", "temperature", "description", "precipitation")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings")

        # Настройка заголовков
        self.tree.heading("date", text="Дата")
        self.tree.heading("temperature", text="Температура (°C)")
        self.tree.heading("description", text="Описание погоды")
        self.tree.heading("precipitation", text="Осадки")

        # Настройка ширины колонок
        self.tree.column("date", width=120)
        self.tree.column("temperature", width=120)
        self.tree.column("description", width=300)
        self.tree.column("precipitation", width=80)

        # Добавление скроллбара
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def create_button_frame(self):
        """Фрейм с кнопками сохранения/загрузки"""
        button_frame = tk.Frame(self.root)
        button_frame.pack(fill="x", padx=10, pady=5)

        self.save_button = tk.Button(button_frame, text="Сохранить в JSON", command=self.save_to_file, bg="lightblue")
        self.save_button.pack(side="left", padx=5)

        self.load_button = tk.Button(button_frame, text="Загрузить из JSON", command=self.load_from_file_dialog, bg="lightblue")
        self.load_button.pack(side="left", padx=5)

        self.delete_button = tk.Button(button_frame, text="Удалить выбранную запись", command=self.delete_entry, bg="lightcoral")
        self.delete_button.pack(side="right", padx=5)

    def validate_date(self, date_str):
        """Проверка формата даты"""
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def add_entry(self):
        """Добавление новой записи"""
        date = self.date_entry.get().strip()
        temp_str = self.temp_entry.get().strip()
        description = self.desc_entry.get().strip()
        precipitation = self.precipitation_var.get()

        # Проверка даты
        if not self.validate_date(date):
            messagebox.showerror("Ошибка", "Дата должна быть в формате ГГГГ-ММ-ДД")
            return

        # Проверка температуры
        try:
            temperature = float(temp_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Температура должна быть числом")
            return

        # Проверка описания
        if not description:
            messagebox.showerror("Ошибка", "Описание погоды не может быть пустым")
            return

        # Добавление записи
        self.entries.append({
            "date": date,
            "temperature": temperature,
            "description": description,
            "precipitation": "Да" if precipitation else "Нет"
        })

        # Очистка полей
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.temp_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        self.precipitation_var.set(False)

        # Обновление отображения
        self.refresh_display()
        messagebox.showinfo("Успех", "Запись добавлена")

    def delete_entry(self):
        """Удаление выбранной записи"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись для удаления")
            return

        if messagebox.askyesno("Подтверждение", "Удалить выбранную запись?"):
            # Получение индекса выбранной записи
            for item in selected:
                index = self.tree.index(item)
                # Удаляем из оригинального списка (не из отфильтрованного)
                # Для простоты удаляем по дате и температуре
                item_values = self.tree.item(item)["values"]
                for i, entry in enumerate(self.entries):
                    if (entry["date"] == item_values[0] and
                        entry["temperature"] == float(item_values[1]) and
                        entry["description"] == item_values[2] and
                        entry["precipitation"] == item_values[3]):
                        del self.entries[i]
                        break
            self.refresh_display()

    def apply_filter(self):
        """Применение фильтров"""
        filter_date = self.filter_date_entry.get().strip()
        filter_temp_str = self.filter_temp_entry.get().strip()

        filtered_entries = self.entries.copy()

        # Фильтр по дате
        if filter_date:
            if not self.validate_date(filter_date):
                messagebox.showerror("Ошибка", "Неверный формат даты в фильтре")
                return
            filtered_entries = [e for e in filtered_entries if e["date"] == filter_date]

        # Фильтр по температуре
        if filter_temp_str:
            try:
                filter_temp = float(filter_temp_str)
                filtered_entries = [e for e in filtered_entries if e["temperature"] > filter_temp]
            except ValueError:
                messagebox.showerror("Ошибка", "Температура фильтра должна быть числом")
                return

        self.display_entries(filtered_entries)

    def reset_filter(self):
        """Сброс фильтрации"""
        self.filter_date_entry.delete(0, tk.END)
        self.filter_temp_entry.delete(0, tk.END)
        self.refresh_display()

    def display_entries(self, entries_list):
        """Отображение записей в таблице"""
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Добавление записей
        for entry in entries_list:
            self.tree.insert("", tk.END, values=(
                entry["date"],
                entry["temperature"],
                entry["description"],
                entry["precipitation"]
            ))

    def refresh_display(self):
        """Обновление отображения всех записей"""
        self.display_entries(self.entries)

    def save_to_file(self):
        """Сохранение в JSON файл"""
        try:
            with open(self.filename, "w", encoding="utf-8") as f:
                json.dump(self.entries, f, ensure_ascii=False, indent=4)
            messagebox.showinfo("Успех", f"Данные сохранены в {self.filename}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить файл: {e}")

    def load_from_file(self, filename):
        """Загрузка из JSON файла"""
        if os.path.exists(filename):
            try:
                with open(filename, "r", encoding="utf-8") as f:
                    self.entries = json.load(f)
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить файл: {e}")
                self.entries = []
        else:
            self.entries = []

    def load_from_file_dialog(self):
        """Загрузка из выбранного JSON файла"""
        filename = filedialog.askopenfilename(
            title="Выберите JSON файл",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            self.load_from_file(filename)
            self.refresh_display()
            messagebox.showinfo("Успех", f"Данные загружены из {filename}")

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiary(root)
    root.mainloop()

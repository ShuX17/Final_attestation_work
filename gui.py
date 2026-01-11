import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from model import Csv, Texts
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class ShopTrendsAnalyzerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.withdraw()  # Скрываем главное окно
        self.csv_handler = None  # Экземпляр класса Csv
        self.file_path = ""      # путь к файлу
        self.selected_columns = []
        self.filtered_data = None  # Переменная для хранения фильтрованных данных
        self.search_queries = []   # Строки поиска
        self.analysis_results = None  # Результат анализа
        self.analysis_window_ref = None  # Хранение ссылки на окно анализа
        self.right_frame = None  # Новый атрибут для правого фрейма
        self.choice1_result = None  # Переменная для сохранения результата Выбор 1
        self.choice2_result = None  # Переменная для сохранения результата Выбор 2
        self.choice1_label = None  # Метка для Выбор 1
        self.choice2_label = None  # Метка для Выбор 2
        self.canvas = None  # Переменная для текущего холста
        self.results_df = None  # Итоговые результаты для экспорта
        self.welcome_window()       # Первичное окно

    def welcome_window(self):
        self.welcome_win = tk.Toplevel(self)
        self.welcome_win.title("Добро пожаловать в ShopTrends Analyzer")
        self.welcome_win.geometry("650x270")

        tk.Label(self.welcome_win, text=Texts.welcome_message).pack(pady=20)
        tk.Button(self.welcome_win, text='Продолжить', command=self.application_main).pack(pady=10)

    def application_main(self):
        self.welcome_win.destroy()  # Закрываем старое окно

        # Основная форма приложения
        self.application = tk.Toplevel(self)
        self.application.title("ShopTrends Analyzer")
        self.application.geometry("1024x600")  # Размер окна
        self.application.minsize(width=800, height=600)  # Минимальный размер окна
        self.application.resizable(True, True)  # Масштабируемое окно

        # Главный контейнер
        main_container = tk.Frame(self.application)
        main_container.pack(fill="both", expand=True)

        # Верхняя панель с кнопками
        top_panel = tk.Frame(main_container)
        top_panel.pack(side="top", pady=10)

        # Кнопка Импорта CSV
        button_import_csv = tk.Button(top_panel, text="Импорт CSV", command=self.import_csv)
        button_import_csv.pack(side="left", padx=10)

        # Кнопка Показать (отображает выбранные столбцы)
        button_show_selected = tk.Button(top_panel, text="Показать", state=tk.DISABLED, command=self.show_selected_columns)
        button_show_selected.pack(side="left", padx=10)
        self.button_show_selected = button_show_selected

        # Кнопка Анализ (открывает окно анализа)
        button_analysis = tk.Button(top_panel, text="Анализ", state=tk.DISABLED, command=self.analysis_window)
        button_analysis.pack(side="left", padx=10)
        self.button_analysis = button_analysis

        # Кнопка Удалить (только целую строку)
        button_delete = tk.Button(top_panel, text="Удалить", state=tk.DISABLED, command=self.delete_row)
        button_delete.pack(side="left", padx=10)
        self.button_delete = button_delete

        # Кнопка Выход
        button_exit = tk.Button(top_panel, text="Выход", command=self.quit)
        button_exit.pack(side="right", padx=10)

        # Поля поиска (белый фон, черные буквы)
        style = {'fg': 'black', 'bg': 'white'}
        # Список для выбора столбца поиска
        self.search_column1 = ttk.Combobox(top_panel, values=[])
        self.search_column1.pack(side="right", padx=10)
        self.search_column1.bind('<<ComboboxSelected>>', lambda event: self.apply_filters())

        # Поле для ввода поискового запроса
        self.search_entry1 = tk.Entry(top_panel, **style)
        self.search_entry1.pack(side="right", padx=10)
        self.search_entry1.bind("<KeyRelease>", lambda event: self.apply_filters())

        # Контейнер для выбора столбцов
        select_frame = tk.Frame(main_container)
        select_frame.pack(side="top", pady=10)

        # Контейнер для дерева данных
        tree_frame = tk.Frame(main_container)
        tree_frame.pack(fill="both", expand=True)

        # Виджет Treeview для отображения данных
        self.tree_view = ttk.Treeview(tree_frame, show="headings")  # Без индекса
        self.tree_view.bind("<Double-1>", lambda event: self.edit_cell(event))
        yscrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree_view.yview)
        xscrollbar = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree_view.xview)
        self.tree_view.configure(yscrollcommand=yscrollbar.set, xscrollcommand=xscrollbar.set)
        self.tree_view.grid(row=0, column=0, sticky="nsew")
        yscrollbar.grid(row=0, column=1, sticky="ns")
        xscrollbar.grid(row=1, column=0, sticky="ew")
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)

    def apply_filters(self):
        # Применяет фильтры на основе текущих значений полей поиска
        selected_column = self.search_column1.get()
        search_query = self.search_entry1.get().strip()
        df = self.csv_handler.dataframe

        if selected_column and search_query:
            df = df[df[selected_column].astype(str).str.contains(search_query, case=False, na=False)]
        elif selected_column:
            df = df[[selected_column]]  # Если поисковый запрос пустой, выбираем весь столбец

        self.refresh_table(df)

    def delete_row(self):
        # Удаляет выделенную строку
        if not hasattr(self, 'csv_handler'):
            messagebox.showwarning("Ошибка", "Сначала загрузите CSV-файл!")
            return

        selection = self.tree_view.selection()
        if not selection:
            messagebox.showinfo("Предупреждение", "Нет выделенных элементов.")
            return

        confirm = messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить строку?")
        if not confirm:
            return

        item_id = selection[0]
        row_idx = self.tree_view.index(item_id)
        self.csv_handler.dataframe.drop(index=row_idx, inplace=True)
        self.csv_handler.dataframe.reset_index(drop=True, inplace=True)
        self.csv_handler.dataframe.to_csv(self.file_path, index=False)

        self.refresh_table()

    def show_selected_columns(self):
        # Показывает выбранные столбцы в таблице
        if not hasattr(self, 'csv_handler'):
            messagebox.showwarning("Ошибка", "Сначала загрузите CSV-файл!")
            return

        self.selected_columns = [col for col, var in self.check_vars.items() if var.get()]

        if not self.selected_columns:
            self.selected_columns = self.csv_handler.dataframe.columns.tolist()

        df = self.csv_handler.dataframe[self.selected_columns]
        self.refresh_table(df)

    def import_csv(self):
        # Импортирует CSV-файл
        file_path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv"), ("All Files", "*.*")])
        if not file_path:
            return
        try:
            self.csv_handler = Csv(file_path)
            self.file_path = file_path

            self.button_show_selected.config(state=tk.NORMAL)
            self.button_analysis.config(state=tk.NORMAL)
            self.button_delete.config(state=tk.NORMAL)

            self.create_select_checkboxes()

            self.search_column1['values'] = self.csv_handler.get_columns()

            self.refresh_table()
        except Exception as ex:
            messagebox.showerror("Ошибка", f"Произошла ошибка при открытии файла: {ex}")

    def create_select_checkboxes(self):
        # Создаем чекбоксы для выбора столбцов
        self.check_vars = {}
        select_frame = tk.Frame(self.application)
        select_frame.pack(side="top", pady=10)

        for col in self.csv_handler.dataframe.columns:
            var = tk.BooleanVar()
            chk = tk.Checkbutton(select_frame, text=col, variable=var)
            chk.pack(side="left", padx=5)
            self.check_vars[col] = var

    def refresh_table(self, df=None):
        # Обновляет таблицу данных
        if df is None and self.csv_handler is not None:
            df = self.csv_handler.dataframe

        if df.empty:
            messagebox.showinfo("Результат поиска", "Ничего не найдено.")
            return

        self.tree_view.delete(*self.tree_view.get_children())  # удаляем старые записи
        columns = df.columns.tolist()
        self.tree_view.config(columns=columns)
        for col in columns:
            self.tree_view.heading(col, text=col)
            self.tree_view.column(col, width=max(len(col)*10 + 20, 100))
        for _, row in df.iterrows():
            self.tree_view.insert('', 'end', values=list(row))

        self.filtered_data = df.copy()

    def analysis_window(self):
        # Создание окна анализа данных
        if not hasattr(self, 'csv_handler'):
            messagebox.showwarning("Ошибка", "Сначала загрузите CSV-файл!")
            return

        if self.analysis_window_ref is None or not self.analysis_window_ref.winfo_exists():
            self.analysis_window_ref = tk.Toplevel(self.application)
        else:
            self.analysis_window_ref.deiconify()  # Активируем существующее окно
            return

        self.analysis_window_ref.title("Анализ данных")
        self.analysis_window_ref.geometry("800x600")

        # Левый и правый фреймы
        left_frame = tk.Frame(self.analysis_window_ref)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Поля поиска (белый фон, черные буквы)
        style = {'fg': 'black', 'bg': 'white'}

        if self.right_frame is None:
            self.right_frame = tk.Frame(self.analysis_window_ref)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Блок "Выбор 1"
        tk.Label(left_frame, text="Выбор 1", font=("Helvetica", 14)).pack(pady=10)

        # Выбор столбца для поиска
        self.search_column_analysis1 = ttk.Combobox(left_frame, values=self.csv_handler.get_columns())
        self.search_column_analysis1.pack(pady=5)
        self.search_column_analysis1.bind('<<ComboboxSelected>>', lambda event: self.apply_filters_analysis())

        # Поле для ввода поискового запроса
        self.search_entry_analysis1 = tk.Entry(left_frame, **style)
        self.search_entry_analysis1.pack(pady=5)
        self.search_entry_analysis1.bind("<KeyRelease>", lambda event: self.apply_filters_analysis())

        # Кнопка сохранить выбор 1
        save_choice1_button = tk.Button(left_frame, text="Сохранить", command=lambda: self.save_choice(1))
        save_choice1_button.pack(pady=5)

        # Блок "Выбор 2"
        tk.Label(left_frame, text="Выбор 2", font=("Helvetica", 14)).pack(pady=10)

        # Выбор столбца для поиска
        self.search_column_analysis2 = ttk.Combobox(left_frame, values=self.csv_handler.get_columns())
        self.search_column_analysis2.pack(pady=5)
        self.search_column_analysis2.bind('<<ComboboxSelected>>', lambda event: self.apply_filters_analysis())

        # Поле для ввода поискового запроса
        self.search_entry_analysis2 = tk.Entry(left_frame, **style)
        self.search_entry_analysis2.pack(pady=5)
        self.search_entry_analysis2.bind("<KeyRelease>", lambda event: self.apply_filters_analysis())

        # Кнопка сохранить выбор 2
        save_choice2_button = tk.Button(left_frame, text="Сохранить", command=lambda: self.save_choice(2))
        save_choice2_button.pack(pady=5)

        # Сразу рисуем круговую диаграмму без выбора типа графика
        analyze_button = tk.Button(left_frame, text="Показать график", command=self.perform_analysis)
        analyze_button.pack(pady=10)

        # Кнопка для экспорта в Excel
        export_button = tk.Button(left_frame, text="Экспорт в Excel", command=self.export_results)
        export_button.pack(pady=10)

        # Кнопка для закрытия окна анализа
        close_button = tk.Button(left_frame, text="Закрыть", command=self.close_analysis_window)
        close_button.pack(pady=10)

    def apply_filters_analysis(self):
        # Применяет фильтры на основе текущих значений полей поиска в окне анализа
        selected_column1 = self.search_column_analysis1.get()
        search_query1 = self.search_entry_analysis1.get().strip()
        df = self.csv_handler.dataframe

        if selected_column1 and search_query1:
            df = df[df[selected_column1].astype(str).str.contains(search_query1, case=False, na=False)]
        elif selected_column1:
            df = df[[selected_column1]]  # Если поисковый запрос пустой, выбираем весь столбец

        selected_column2 = self.search_column_analysis2.get()
        search_query2 = self.search_entry_analysis2.get().strip()

        if selected_column2 and search_query2:
            df = df[df[selected_column2].astype(str).str.contains(search_query2, case=False, na=False)]
        elif selected_column2:
            df = df[[selected_column2]]

        self.refresh_table(df)

    def save_choice(self, choice_num):
        # Общий метод для сохранения результатов Выбор 1 и Выбор 2
        if choice_num == 1:
            selected_column = self.search_column_analysis1.get()
            search_query = self.search_entry_analysis1.get().strip()
            
            # Если поле пустое, считаем всё содержимое столбца
            if not search_query:
                result_count = len(self.csv_handler.dataframe[selected_column])
                label_text = selected_column  # Используем название столбца как метку
            else:
                data = self.csv_handler.dataframe[
                    self.csv_handler.dataframe[selected_column].astype(str).str.contains(search_query, case=False, na=False)
                ]
                result_count = len(data)
                label_text = search_query
        
        elif choice_num == 2:
            selected_column = self.search_column_analysis2.get()
            search_query = self.search_entry_analysis2.get().strip()
            
            # Если поле пустое, считаем всё содержимое столбца
            if not search_query:
                result_count = len(self.csv_handler.dataframe[selected_column])
                label_text = selected_column  # Используем название столбца как метку
            else:
                data = self.csv_handler.dataframe[
                    self.csv_handler.dataframe[selected_column].astype(str).str.contains(search_query, case=False, na=False)
                ]
                result_count = len(data)
                label_text = search_query
    
        else:
            return


        if choice_num == 1:
            self.choice1_result = result_count
            self.choice1_label = label_text
            self.search_column_analysis1.set("")  # Очищаем выбор столбца
            self.search_entry_analysis1.delete(0, tk.END)  # Очищаем поле ввода
        elif choice_num == 2:
            self.choice2_result = result_count
            self.choice2_label = label_text
            self.search_column_analysis2.set("")
            self.search_entry_analysis2.delete(0, tk.END)


        messagebox.showinfo("Сохранено", f"Сохранено количество записей для Выбор {choice_num}: {result_count}")

    def perform_analysis(self):
        # Выполняет анализ на основе выбранных критериев
        if self.choice1_result is None or self.choice2_result is None:
            messagebox.showwarning("Ошибка", "Необходимо сохранить результаты для обоих выборов")
            return

        # Очистка предыдущего графика
        self.clear_canvas()

        
        fig, ax = plt.subplots(figsize=(6, 4))

        labels = [self.choice1_label, self.choice2_label]
        sizes = [self.choice1_result, self.choice2_result]
        ax.pie(sizes, labels=labels, autopct='%1.1f%%')
        ax.axis('equal')  # Равномерное соотношение сторон обеспечивает круговую форму.

        canvas = FigureCanvasTkAgg(fig, master=self.right_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Сохраняем ссылку на текущий холст
        self.canvas = canvas

        
        results = {
            "Метка": [self.choice1_label, self.choice2_label],
            "Количество": [self.choice1_result, self.choice2_result]
        }
        self.results_df = pd.DataFrame(results)

    def clear_canvas(self):
        # Функция очистки предыдущего графика
        if self.canvas is not None:
            self.canvas.get_tk_widget().destroy()
            self.canvas = None

    def export_results(self):
        # Экспортирует результат анализа в Excel
        if self.results_df is None:
            messagebox.showinfo("Экспорт", "Нет данных для экспорта.")
            return

        # Подготавка результатов для таблицы Excel
        total_sum = sum(self.results_df["Количество"])
        percentages = [(count / total_sum * 100) for count in self.results_df["Количество"]]
        self.results_df["Процент"] = ["{:.2f}%".format(p) for p in percentages]

        output_file = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files", "*.xlsx")])
        if not output_file:
            return

        try:
            self.results_df.to_excel(output_file, index=False)
            messagebox.showinfo("Экспорт", f"Данные успешно экспортированы в {output_file}.")
        except Exception as err:
            messagebox.showerror("Ошибка", f"Ошибка при экспорте в Excel: {err}")

    def close_analysis_window(self):
        # Закрытие окна Анализ
        if self.analysis_window_ref is not None and self.analysis_window_ref.winfo_exists():
            self.analysis_window_ref.destroy()
            self.analysis_window_ref = None

# Запуск приложения
if __name__ == "__main__":
    app = ShopTrendsAnalyzerApp()
    app.mainloop()
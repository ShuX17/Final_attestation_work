import pandas as pd
from utils import contains_keyword

class Csv:
    def __init__(self, path):
        self.path = path
        self.dataframe = None
        self.load_data()

    def load_data(self):
        """Загружает данные из CSV."""
        try:
            print(f'Пытаемся загрузить файл: {self.path}')
            self.dataframe = pd.read_csv(self.path, encoding='utf-8', index_col=False)  # Индексация отключена
            print(f'Данные успешно загружены.')
        except FileNotFoundError:
            raise ValueError(f"Файл {self.path} не найден.")
        except pd.errors.EmptyDataError:
            raise ValueError(f"Файл пуст или имеет неправильный формат.")
        except pd.errors.ParserError:
            raise ValueError(f"Ошибка парсинга файла {self.path}. Возможно, неверный формат данных.")

    def get_columns(self):
        """Возвращает список заголовков столбцов."""
        return list(self.dataframe.columns)

    def filter_data(self, filters):
        """Фильтрует данные по указанным фильтрам (словарь столбец->ключевое слово)"""
        if not filters:
            return self.dataframe

        conditions = []
        for column, keyword in filters.items():
            condition = self.dataframe[column].apply(contains_keyword, args=(keyword,))
            conditions.append(condition)

        final_mask = pd.concat(conditions, axis=1).any(axis=1)
        return self.dataframe[final_mask]

    def export_to_excel(self, df, filename):
        """Экспортирует DataFrame в Excel."""
        try:
            df.to_excel(filename, index=False)
            print(f"Данные успешно экспортированы в {filename}.")
        except Exception as err:
            print(f"Ошибка при экспорте в Excel: {err}")

    def update_data(self, iid, column_idx, new_value):
        """Обновляет значение в указанной ячейке и сохраняет изменения в CSV."""
        self.dataframe.iat[iid, column_idx] = new_value
        self.dataframe.to_csv(self.path, index=False)

class Texts:
    welcome_message = (
        "\nДобро пожаловать в программу \"ShopTrends Analyzer\"!\n\n"
        "Программа представляет собой графический интерфейс для анализа данных из CSV-файлов.\n"
        "Она позволяет:\n"
        "- Загружать файлы формата .csv,\n"
        "- Выбирать интересующие столбцы,\n"
        "- Фильтровать строки по заданному критерию,\n"
        "- Проводить простой статистический анализ и выводить данные в виде круговой диаграммы.\n"
        "Кроме того, результаты анализа можно экспортировать в Excel."
    )
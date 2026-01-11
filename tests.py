import unittest
from gui import ShopTrendsAnalyzerApp
from model import Csv
import pandas as pd
import os


class TestShopTrendsAnalyzer(unittest.TestCase):
    def setUp(self):
        """Подготовка теста"""
        self.app = ShopTrendsAnalyzerApp()
        self.test_file = "/data/data.csv"
        self.load_test_data()  # Автоматически загружаем тестовый файл

    def load_test_data(self):
        """Автоматически импортируем тестовый CSV-файл"""
        self.app.import_csv(self.test_file)

    def test_import_csv(self):
        """Проверяем, что файл CSV успешно загружается."""
        self.assertTrue(hasattr(self.app, 'csv_handler'))  
        self.assertIsInstance(self.app.csv_handler, Csv)   

    def test_apply_filters(self):
        """Проверяет работу фильтров."""
        self.app.search_column1.set("ColumnName")
        self.app.search_entry1.insert(0, "TestValue")
        self.app.apply_filters()
        filtered_data = self.app.filtered_data
        self.assertFalse(filtered_data.empty)

    def test_perform_analysis(self):
        """Проверяет выполнение анализа данных."""
        self.app.search_column_analysis1.set("ColumnName")
        self.app.search_entry_analysis1.insert(0, "TestValue")
        self.app.save_choice(1)
        self.app.search_column_analysis2.set("AnotherColumn")
        self.app.search_entry_analysis2.insert(0, "OtherValue")
        self.app.save_choice(2)
        self.app.perform_analysis()
        self.assertIsNotNone(self.app.results_df)

    def tearDown(self):
        """Завершение теста."""
        del self.app


if __name__ == '__main__':
    unittest.main()
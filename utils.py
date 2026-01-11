import re

def contains_keyword(text, keyword):
    """Проверяет, содержится ли указанное ключевое слово в тексте (регулярное выражение)"""
    pattern = re.compile(re.escape(keyword), re.IGNORECASE)
    return bool(pattern.search(str(text)))
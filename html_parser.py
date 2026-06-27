import re
import logging

def strip_tags(html_fragment):
    """Убирает HTML-теги из фрагмента, заменяя их на пробелы."""
    text = re.sub(r'<br\s*/?>', '\n', html_fragment, flags=re.IGNORECASE)
    text = re.sub(r'<p[^>]*>', '\n', text, flags=re.IGNORECASE)
    text = re.sub(r'</p>', '\n', text, flags=re.IGNORECASE)
    text = re.sub(r'<[^>]+>', ' ', text)
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n\s*\n+', '\n', text)
    return text.strip()
def extract_html_content(html_content):
    """
    Умный парсер HTML-таблиц: извлекает содержимое ПРАВОЙ колонки каждой строки таблицы.
    Если HTML не содержит таблиц — извлекает весь текст как обычно (fallback).

    Логика:
    - Для каждой строки <tr> находим все ячейки <td>.
    - Если ячеек >= 2, берём ПОСЛЕДНЮЮ (правую) — там спецификация.
    - Если ячейка одна — берём её (заголовки и широкие строки).
    - Короткие строки левой колонки (< 120 символов) при наличии правой — пропускаются.
    """
    # Удаляем стили и скрипты
    html_content = re.sub(r'<style[^>]*>[\s\S]*?</style>', '', html_content, flags=re.IGNORECASE)
    html_content = re.sub(r'<script[^>]*>[\s\S]*?</script>', '', html_content, flags=re.IGNORECASE)

    # Ищем строки таблицы
    rows = re.findall(r'<tr[^>]*>([\s\S]*?)</tr>', html_content, flags=re.IGNORECASE)

    if not rows:
        # Таблиц нет — просто убираем теги
        logging.info("HTML-таблицы не обнаружены. Используется стандартная очистка.")
        text = re.sub(r'<[^>]+>', '\n', html_content)
        text = re.sub(r'[ \t]+', ' ', text)
        text = re.sub(r'\n\s*\n+', '\n', text)
        return text.strip()

    texts = []
    for row in rows:
        # Находим все <td> в строке
        cells = re.findall(r'<td[^>]*>([\s\S]*?)</td>', row, flags=re.IGNORECASE)

        if not cells:
            # Строка без <td> — возможно, заголовок <th>
            header_cells = re.findall(r'<th[^>]*>([\s\S]*?)</th>', row, flags=re.IGNORECASE)
            for cell in header_cells:
                t = strip_tags(cell)
                if t and len(t) > 250:
                    texts.append(t)
            continue

        if len(cells) == 1:
            # Одна ячейка — берём её (широкая строка или заголовок)
            t = strip_tags(cells[0])
            if t and len(t) > 250:
                texts.append(t)
        else:
            # Несколько ячеек — берём ТОЛЬКО правую (последнюю)
            right_cell_text = strip_tags(cells[-1])
            # Оставляем только большие блоки текста (спецификации), игнорируя короткие метаданные
            if right_cell_text and len(right_cell_text) > 250:
                texts.append(right_cell_text)

    result = '\n'.join(texts)
    logging.info(f"Извлечено строк из правой колонки таблицы: {len(texts)}. Символов: {len(result)}.")
    return result

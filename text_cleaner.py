import logging

def deduplicate_text_lines(text, window=10):
    """
    Убирает повторяющиеся блоки строк из текста ещё до отправки в ИИ.
    Алгоритм: скользящее окно из `window` строк. Если текущая строка уже встречалась
    ранее в тексте, она пропускается.
    """
    lines = text.split('\n')
    seen = set()
    result = []

    for line in lines:
        normalized = line.strip().lower()
        # Пропускаем пустые и очень короткие строки (не дедуплицируем)
        if len(normalized) < 10:
            result.append(line)
            continue
        if normalized in seen:
            continue
        seen.add(normalized)
        result.append(line)

    deduped_text = '\n'.join(result)
    original_lines = len(lines)
    new_lines = len(result)
    removed = original_lines - new_lines
    if removed > 0:
        logging.info(f"Текстовая дедупликация: удалено {removed} повторяющихся строк ({original_lines} → {new_lines}).")
    return deduped_text


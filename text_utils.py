def remove_duplicate_items(items):

    seen = set()
    result = []

    for item in items:

        key = (
            item.get("type", ""),
            " ".join(item.get("text", "").lower().split())
        )

        if key in seen:
            continue

        seen.add(key)
        result.append(item)

    return result
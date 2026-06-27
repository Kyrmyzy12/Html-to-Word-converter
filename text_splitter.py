import re


def smart_split(text, max_length=12000):

    sections = re.split(
        r'(?=^\d+\.\s)',
        text,
        flags=re.MULTILINE
    )

    chunks = []

    current = ""

    for section in sections:

        if len(current) + len(section) <= max_length:

            current += section

        else:

            if current:
                chunks.append(current)

            current = section

    if current:
        chunks.append(current)

    return chunks
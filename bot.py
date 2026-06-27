import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, FSInputFile

from config import BOT_TOKEN
from gemini_service import ask_gemini
from prompt_loader import load_prompt
from docx_creator import create_docx
from excel_creator import create_excel
from text_splitter import smart_split
from html_parser import extract_html_content
from text_cleaner import deduplicate_text_lines
from text_utils import remove_duplicate_items

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

os.makedirs("generated", exist_ok=True)

@dp.message(CommandStart())
async def start_handler(message: Message):
    await message.answer(
        "👋 Добро пожаловать в HTML → Word Converter!\n\n"
        "📄 Отправьте HTML-файл.\n"
        "🤖 Я обработаю его через ИИ.\n"
        "📝 Сформирую Word-документ.\n"
        "📤 И отправлю готовый .docx файл."
    )

async def process_chunk(chunk, word_prompt, excel_prompt):

    import json

    word_task = asyncio.to_thread(
        ask_gemini,
        f"""
{word_prompt}

HTML документ:

{chunk}
"""
    )

    excel_task = asyncio.to_thread(
        ask_gemini,
        f"""
{excel_prompt}

HTML документ:

{chunk}
"""
    )

    word_result, excel_result = await asyncio.gather(
        word_task,
        excel_task
    )

    if word_result is None or excel_result is None:
        return None, None

    word_result = word_result.replace("```json", "").replace("```", "").strip()
    excel_result = excel_result.replace("```json", "").replace("```", "").strip()

    word_json = json.loads(word_result)
    excel_json = json.loads(excel_result)

    return word_json["items"], excel_json

@dp.message(F.document)
async def file_handler(message: Message):
    print("Получен файл")
    document = message.document

    if not document.file_name.lower().endswith(".html"):
        await message.answer(
            "❌ Отправьте файл в формате .html"
        )
        return

    try:

        await message.answer(
            "📥 Получаю HTML-файл..."
        )

        file = await bot.get_file(document.file_id)

        file_path = f"generated/{document.file_name}"

        await bot.download_file(
            file.file_path,
            destination=file_path
        )
        with open(
                file_path,
                "r",
                encoding="utf-8",
                errors="ignore"
        ) as f:
            html_content = f.read()

        clean_text = extract_html_content(html_content)

        clean_text = deduplicate_text_lines(clean_text)

        print("HTML прочитан")

        await message.answer(
            "🤖 Отправляю документ в AI..."
        )
        word_prompt = load_prompt("prompt_word.txt")
        excel_prompt = load_prompt("prompt_excel.txt")

        chunks = smart_split(clean_text)

        word_parts = []
        excel_items = []

        for i, chunk in enumerate(chunks):

            await message.answer(
                f"📄 Обрабатываю часть {i + 1}/{len(chunks)}..."
            )

            word_items, excel_part = await process_chunk(
                chunk,
                word_prompt,
                excel_prompt
            )

            if word_items is None:
                await message.answer("❌ Ошибка обработки.")
                return

            word_parts.extend(word_items)
            excel_items.extend(excel_part)

        seen = set()
        unique_items = []

        for item in excel_items:

            key = item.get("name", "").strip().lower()

            if key in seen:
                continue

            seen.add(key)
            unique_items.append(item)

        word_result = remove_duplicate_items(word_parts)
        excel_items = unique_items

        items = excel_items

        print(type(word_result))
        print(type(excel_items))

        await message.answer(
            "📝 Формирую Word-документ..."
        )

        filename = os.path.splitext(document.file_name)[0]

        docx_path = f"generated/{filename}.docx"
        excel_path = f"generated/{filename}.xlsx"

        create_docx(
            word_result,
            docx_path
        )

        create_excel(
            items,
            excel_path
        )

        await message.answer(
            "📤 Отправляю готовый документ..."
        )

        docx_file = FSInputFile(docx_path)

        await message.answer_document(
            docx_file,
            caption="📄 Word готов"
        )

        excel_file = FSInputFile(excel_path)

        await message.answer_document(
            excel_file,
            caption="📊 Excel готов"
        )
        await message.answer(
            f"✅ Готово!\n\n"
            f"Размер HTML: {len(html_content)} символов\n"
            f"Размер текста: {len(clean_text)} символов"
        )

        print("=" * 50)
        print(clean_text[:3000])
        print("=" * 50)

    except Exception as e:

        await message.answer(
            f"❌ Ошибка:\n{str(e)}"
        )

        print(e)

async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
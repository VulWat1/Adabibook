import os
import io
import json
import random
import logging
import requests
from pathlib import Path
import telebot
from telebot import types
import fitz  # PyMuPDF

# ---------------- CONFIG ----------------
TOKEN = "8062669971:AAEsxJcGC-7S0G5YTIDTpviLEEuRgMKxplMk"
# Если хочешь, чтобы бот скачивал PDF сам — укажи ссылку.
# Иначе положи файл book.pdf рядом с этим скриптом.
PDF_URL = "https://new.bizdin.kg/media/books/adabii-okuu-3grade-for-kyrgyz.pdf"
LOCAL_PDF = "book.pdf"
PAGE_START = 82
PAGE_END = 123

DATA_DIR = Path("data")
IMGS_DIR = DATA_DIR / "pages_images"
TEXT_FILE = DATA_DIR / "pages_text.json"
USER_FILE = DATA_DIR / "user_data.json"

# ---------------- SETUP ----------------
logging.basicConfig(level=logging.INFO)
bot = telebot.TeleBot(TOKEN)
DATA_DIR.mkdir(exist_ok=True)
IMGS_DIR.mkdir(parents=True, exist_ok=True)

# in-memory user storage, persisted to USER_FILE
user_data = {}

# ---------------- UTIL: persist user data ----------------
def load_user_data():
    global user_data
    if USER_FILE.exists():
        try:
            user_data = json.loads(USER_FILE.read_text(encoding="utf-8"))
        except Exception:
            user_data = {}
    else:
        user_data = {}

def save_user_data():
    USER_FILE.write_text(json.dumps(user_data, ensure_ascii=False, indent=2), encoding="utf-8")

# init load
load_user_data()

def init_user(uid):
    uid = str(uid)
    if uid not in user_data:
        user_data[uid] = {
            "score": 0,
            "quiz_completed": 0,
            "fill_completed": 0,
            "current_game": None
        }
        save_user_data()

# ---------------- PDF helpers ----------------
def download_pdf(url, out_path):
    logging.info("Downloading PDF from %s", url)
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    out_path = Path(out_path)
    out_path.write_bytes(r.content)
    logging.info("Saved PDF to %s", out_path)
    return out_path

def extract_pages_text(pdf_path, start, end):
    doc = fitz.open(str(pdf_path))
    pages_text = {}
    for p in range(start - 1, min(end, doc.page_count)):
        page = doc.load_page(p)
        text = page.get_text().strip()
        pages_text[str(p + 1)] = text
    doc.close()
    # save
    TEXT_FILE.write_text(json.dumps(pages_text, ensure_ascii=False, indent=2), encoding="utf-8")
    return pages_text

def make_page_images(pdf_path, start, end, out_dir):
    doc = fitz.open(str(pdf_path))
    saved = []
    for p in range(start - 1, min(end, doc.page_count)):
        page = doc.load_page(p)
        pix = page.get_pixmap(dpi=150)  # good quality, works without poppler
        out_path = Path(out_dir) / f"page_{p+1}.jpg"
        pix.save(str(out_path))
        saved.append(str(out_path))
    doc.close()
    return saved

# ---------------- PREPARE DATA ----------------
def prepare_data(chat_id=None):
    # try local PDF first
    pdf_path = None
    if Path(LOCAL_PDF).exists():
        pdf_path = LOCAL_PDF
    else:
        # download to data/book.pdf
        try:
            pdf_path = str(DATA_DIR / "book.pdf")
            download_pdf(PDF_URL, pdf_path)
        except Exception as e:
            logging.exception("Failed to download PDF: %s", e)
            raise

    # extract text and images
    pages_text = extract_pages_text(pdf_path, PAGE_START, PAGE_END)
    make_page_images(pdf_path, PAGE_START, PAGE_END, IMGS_DIR)
    return pages_text

# ---------------- GAME: missing word ----------------
def generate_missing_word_question(page_text):
    if not page_text or len(page_text.strip()) < 10:
        return None
    import re
    sentences = re.split(r'[\n\.\?\!]+', page_text)
    candidates = [s.strip() for s in sentences if len(s.strip().split()) >= 4]
    if not candidates:
        return None
    sentence = random.choice(candidates)
    words = [w.strip(',.«»"()') for w in sentence.split() if w.strip()]
    candidates_words = [w for w in words if len(w) > 3]
    if not candidates_words:
        candidates_words = words
    if not candidates_words:
        return None
    answer = random.choice(candidates_words)
    masked = sentence.replace(answer, "_____", 1)

    # distractors: choose other distinct words from page text
    all_words = [w.strip(',.«»"()') for w in page_text.split() if len(w.strip(',.«»"()')) > 2]
    distractors = []
    tries = 0
    while len(distractors) < 3 and tries < 200:
        tries += 1
        cand = random.choice(all_words)
        if cand.lower() != answer.lower() and cand not in distractors:
            distractors.append(cand)
    # if not enough distractors, fill with random derivations
    while len(distractors) < 3:
        distractors.append("...")

    options = distractors[:3] + [answer]
    random.shuffle(options)
    return {"masked": masked, "answer": answer, "options": options, "sentence": sentence}

# ---------------- BOT COMMANDS ----------------
@bot.message_handler(commands=['start'])
def cmd_start(message):
    init_user(message.from_user.id)
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("📚 Читать (Страницы)", "🎮 Игры")
    markup.row("📈 Мой прогресс", "ℹ️ Помощь")
    bot.send_message(message.chat.id,
                     "Салам! Я бот для изучения «Адабий окуу» (страницы 82–123).\n\n"
                     "Нажми /prepare чтобы подготовить страницы (один раз) или положи book.pdf рядом с ботом.\n\n"
                     "Выбери действие ниже.",
                     reply_markup=markup)

@bot.message_handler(commands=['prepare'])
def cmd_prepare(message):
    sent = bot.reply_to(message, "Готовлю данные — извлекаю страницы. Подожди...")
    try:
        prepare_data()
        bot.edit_message_text("✅ Данные подготовлены: страницы сохранены в data/pages_images и текст в data/pages_text.json.",
                              chat_id=message.chat.id, message_id=sent.message_id)
    except Exception as e:
        bot.edit_message_text(f"❌ Ошибка при подготовке: {e}", chat_id=message.chat.id, message_id=sent.message_id)

@bot.message_handler(commands=['page'])
def cmd_page(message):
    # /page N
    parts = message.text.split()
    if len(parts) < 2:
        bot.reply_to(message, "Пример: /page 82")
        return
    try:
        n = int(parts[1])
    except:
        bot.reply_to(message, "Неверный номер страницы.")
        return
    if n < PAGE_START or n > PAGE_END:
        bot.reply_to(message, f"Номер должен быть от {PAGE_START} до {PAGE_END}.")
        return

    # Ensure data prepared
    if not TEXT_FILE.exists() or not any(IMGS_DIR.iterdir()):
        try:
            prepare_data()
        except Exception as e:
            bot.reply_to(message, f"Не удалось подготовить данные: {e}")
            return

    # send choices: Image or Text
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🖼 Картинка", callback_data=f"view_img_{n}"))
    kb.add(types.InlineKeyboardButton("📄 Текст", callback_data=f"view_txt_{n}"))
    bot.send_message(message.chat.id, f"Выберите режим просмотра — страница {n}", reply_markup=kb)

# quick menu handling (text buttons)
@bot.message_handler(func=lambda m: m.text == "📚 Читать (Страницы)")
def pages_menu(m):
    # create keyboard with several pages per row
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=3)
    for i in range(PAGE_START, PAGE_END + 1):
        markup.add(f"Стр. {i}")
    markup.add("⬅️ Назад")
    bot.send_message(m.chat.id, "Выберите страницу:", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text and m.text.startswith("Стр. "))
def page_shortcut(m):
    try:
        n = int(m.text.split()[1])
    except:
        bot.reply_to(m, "Неверный формат.")
        return
    # reuse /page behavior
    fake = types.Message.de_json(json.loads(m.json), bot)
    fake.text = f"/page {n}"
    cmd_page(m)

@bot.callback_query_handler(func=lambda call: call.data.startswith("view_"))
def callback_view(call):
    data = call.data
    # format view_img_N or view_txt_N
    try:
        mode, typ, n = data.split("_")
        n = int(n)
    except:
        bot.answer_callback_query(call.id, "Ошибка данных.")
        return

    if typ == "img":
        img_path = IMGS_DIR / f"page_{n}.jpg"
        if img_path.exists():
            with open(img_path, "rb") as f:
                bot.send_chat_action(call.message.chat.id, "upload_photo")
                bot.send_photo(call.message.chat.id, f, caption=f"Страница {n}")
        else:
            bot.send_message(call.message.chat.id, "Изображение страницы не найдено. Запустите /prepare")
    elif typ == "txt":
        if TEXT_FILE.exists():
            pages_text = json.loads(TEXT_FILE.read_text(encoding="utf-8"))
            txt = pages_text.get(str(n), "").strip()
            if not txt:
                bot.send_message(call.message.chat.id, "Текст страницы пустой или не найден.")
            else:
                # send first chunk and provide "Показать полностью" кнопкой
                if len(txt) > 1500:
                    kb = types.InlineKeyboardMarkup()
                    kb.add(types.InlineKeyboardButton("Показать полностью", callback_data=f"fulltxt_{n}"))
                    bot.send_message(call.message.chat.id, txt[:1500] + "...", reply_markup=kb)
                else:
                    bot.send_message(call.message.chat.id, txt)
        else:
            bot.send_message(call.message.chat.id, "Тексты не найдены. Запустите /prepare")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data.startswith("fulltxt_"))
def callback_fulltxt(call):
    _, n = call.data.split("_")
    n = int(n)
    pages_text = json.loads(TEXT_FILE.read_text(encoding="utf-8"))
    txt = pages_text.get(str(n), "").strip()
    if txt:
        bot.send_message(call.message.chat.id, txt)
    else:
        bot.send_message(call.message.chat.id, "Текст не найден.")
    bot.answer_callback_query(call.id)

# ---------------- GAMES ----------------
@bot.message_handler(commands=['game'])
def cmd_game(message):
    # choose random page and give missing-word question
    if not TEXT_FILE.exists():
        bot.reply_to(message, "Данные не подготовлены. Выполните /prepare")
        return
    pages_text = json.loads(TEXT_FILE.read_text(encoding="utf-8"))
    page = random.choice(list(pages_text.keys()))
    q = generate_missing_word_question(pages_text[page])
    if not q:
        bot.reply_to(message, "Не удалось сгенерировать задание. Попробуйте ещё раз.")
        return
    # send question with options
    kb = types.InlineKeyboardMarkup()
    for opt in q["options"]:
        # callback encodes answer and correct
        kb.add(types.InlineKeyboardButton(opt, callback_data=f"mw|{q['answer']}|{opt}"))
    bot.send_message(message.chat.id, f"Страница {page}\n\n{q['masked']}", reply_markup=kb)

@bot.message_handler(func=lambda m: m.text == "🎮 Игры")
def games_menu(m):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("❓ Какого слова не хватает", "🔀 Случайная страница")
    markup.add("⬅️ Назад")
    bot.send_message(m.chat.id, "Выберите игру:", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == "❓ Какого слова не хватает")
def play_missing_ui(m):
    # use /game behavior
    fake = types.Message.de_json(json.loads(m.json), bot)
    fake.text = "/game"
    cmd_game(m)

@bot.callback_query_handler(func=lambda call: call.data.startswith("mw|"))
def mw_answer(call):
    try:
        _, correct, chosen = call.data.split("|", 2)
    except:
        bot.answer_callback_query(call.id, "Ошибка ответа")
        return
    uid = str(call.from_user.id)
    init_user(uid)
    if chosen == correct:
        user_data[uid]["score"] += 10
        user_data[uid]["fill_completed"] = user_data[uid].get("fill_completed", 0) + 1
        save_user_data()
        bot.edit_message_text(f"✅ Правильно! Слово: {correct}\n\n+10 очков", chat_id=call.message.chat.id, message_id=call.message.message_id)
    else:
        bot.edit_message_text(f"❌ Неверно. Ваш ответ: {chosen}\nПравильный ответ: {correct}", chat_id=call.message.chat.id, message_id=call.message.message_id)
    bot.answer_callback_query(call.id)

# ---------------- Progress & Help ----------------
@bot.message_handler(func=lambda m: m.text == "📈 Мой прогресс")
def show_progress(m):
    uid = str(m.from_user.id)
    init_user(uid)
    data = user_data[uid]
    text = f"📊 Твой прогресс:\n\n🏆 Очки: {data.get('score',0)}\n" \
           f"✏️ Пройдено заданий: {data.get('fill_completed',0)}\n"
    bot.send_message(m.chat.id, text)

@bot.message_handler(func=lambda m: m.text == "ℹ️ Помощь")
def help_cmd(m):
    txt = ("ℹ️ Помощь:\n\n"
           "/prepare — подготовить страницы (один раз)\n"
           "/page N — открыть страницу N (82–123)\n"
           "/game — начать игру (какого слова не хватает)\n\n"
           "Можно положить book.pdf рядом с ботом, или бот сам скачает PDF при /prepare.\n"
           "Код использует PyMuPDF (fitz) — не требует Poppler.\n")
    bot.send_message(m.chat.id, txt)

# fallback text handler
@bot.message_handler(func=lambda m: True)
def all_handler(m):
    text = m.text.strip()
    if text == "🔀 Случайная страница":
        # pick random
        n = random.randint(PAGE_START, PAGE_END)
        fake = types.Message.de_json(json.loads(m.json), bot)
        fake.text = f"/page {n}"
        cmd_page(m)
        return
    # otherwise hint
    bot.send_message(m.chat.id, "Не понял. Используй меню или /help.")

# ---------------- RUN ----------------
if __name__ == "__main__":
    print("Bot started...")
    bot.infinity_polling()

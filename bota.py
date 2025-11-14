import telebot
from telebot import types
import json
import random

BOT_TOKEN = "8062669971:AAEsxJcGC-7S0G5YTIDTpviLEEuRgMKxplMk"
bot = telebot.TeleBot(BOT_TOKEN)

user_data = {}

CONTENT = {
    "poems": [
        {
            "title": "Жакшы китеп",
            "author": "Б. Асаналиев",
            "lines": [
                "Жакшы китеп окусаң, Көп нерсени билесиң.",
                "Каарман менен бир кейип, Күлсө, кошо күлөсүң.",
                "Жакшы китеп – сырдашың, Жакын досуң – кыйбасың."
            ]
        },
        {
            "title": "Коңур күз",
            "author": "М. Алыбаев",
            "lines": [
                "Буркурап согуп күзгү жел, Буудайдын башын жайкаган.",
                "Коюнга батпай береке, Коңур күз артык баарынан."
            ]
        },
        {
            "title": "Дарак ыйлайбы?",
            "theme": "Жаратылышты коргоо"
        }
    ],
    "stories": [
        {
            "title": "Эң мыкты дос",
            "theme": "Китеп жөнүндө",
            "hero": "Апаз",
            "message": "Китеп - эң жакшы дос"
        },
        {
            "title": "Ала-Тоо - Ата Журтубуз",
            "theme": "Мекен",
            "author": "Б. Асаналиев"
        },
        {
            "title": "Эне жана бейиштин мөмөсү",
            "theme": "Өрүк жөнүндө уламыш"
        }
    ],
    "proverbs": [
        "Эр эмгегин жер жебейт",
        "Нан - баарынан улук",
        "Ата Журтуң - алтын бешигиң",
        "Туулган жердин топурагы - алтын",
        "Жаратылышты коргоо - Мекенди коргоо"
    ]
}

QUIZ_QUESTIONS = [
    {
        "question": "Апаз балдарга өзүнүн досу жөнүндө эмне деди?",
        "options": ["Менин досум - китеп", "Менин досум - досторум", "Менин досум - спорт", "Менин досум - окуу"],
        "correct": 0,
        "explanation": "Апаз: 'Китеп - менин эң жакын, эң жакшы, эң кымбат досум!' деди."
    },
    {
        "question": "Ата Журтубуз эмне үчүн Ала-Тоо деп аталат?",
        "options": ["Кары эригендиктен ала-телек тартат", "Түстүү гүлдөр өсөт", "Аскасы асман тиреген", "Баатыр Манас жашаган"],
        "correct": 0,
        "explanation": "Тоо чокулары жай мезгилинде күңгөй жагынан кары эригендиктен ала-телек тартып калат."
    },
    {
        "question": "Эмне үчүн өрүктү 'бейиштин мөмөсү' деп атап калышты?",
        "options": ["Карыган эненин мүрзөсүнөн өскөн", "Бейишке окшош даамдуу", "Алыстан алып келишкен", "Баарынан кымбат"],
        "correct": 0,
        "explanation": "Карыган эненин оозунда кеткен жемиштин данеги мүрзөдөн өнүп чыгып, бейиштин мөмөсү болуп калган."
    },
    {
        "question": "Кумурска жалкоого эмне айтты?",
        "options": ["Күн менен жарышам, өмүр менен жарышам", "Эртең иштейм", "Уктайын", "Эмгек - береке"],
        "correct": 0,
        "explanation": "Кумурска: 'Тынбай иштеп, эмгек кылам. Күн менен жарышам, өмүр менен жарышам' деди."
    },
    {
        "question": "Нан дасторконго келип жеткиче эмне болот?",
        "options": ["Адамдын көп эмгегинен өтөт", "Базардан сатып алынат", "Токойдон табылат", "Самолёттон келет"],
        "correct": 0,
        "explanation": "Нан дасторконго келип жеткиче адамдын бир топ эмгегинен, маңдай теринен улам кыйла жолду басып өтөт."
    }
]

FILL_BLANKS = [
    {
        "text": "Жакшы китеп окусаң, көп нерсени ____",
        "answer": "билесиң",
        "options": ["билесиң", "көрөсүң", "угасың", "окуйсуң"]
    },
    {
        "text": "Китеп - менин эң ____, эң жакшы, эң кымбат досум",
        "answer": "жакын",
        "options": ["жакын", "мыкты", "сонун", "кооз"]
    },
    {
        "text": "Эр эмгегин жер ____",
        "answer": "жебейт",
        "options": ["жебейт", "билет", "көрөт", "ойлойт"]
    },
    {
        "text": "Ата Журтуң - алтын ____",
        "answer": "бешигиң",
        "options": ["бешигиң", "досуң", "китебиң", "үйүң"]
    },
    {
        "text": "Туулган жердин топурагы - ____",
        "answer": "алтын",
        "options": ["алтын", "кымбат", "ыйык", "сонун"]
    }
]

GUESS_WORK = [
    {
        "quote": "Жакшы китеп – сырдашың, Жакын досуң – кыйбасың",
        "title": "Жакшы китеп",
        "author": "Б. Асаналиев"
    },
    {
        "quote": "Коюнга батпай береке, Коңур күз артык баарынан",
        "title": "Коңур күз",
        "author": "М. Алыбаев"
    },
    {
        "description": "Балдар өз достору тууралуу мактанып жатышты. Бирок Апаз китепти эң мыкты дос деди.",
        "title": "Эң мыкты дос"
    }
]


def init_user(user_id):
    # """Инициализация нового пользователя"""
    if user_id not in user_data:
        user_data[user_id] = {
            "score": 0,
            "quiz_completed": 0,
            "fill_completed": 0,
            "guess_completed": 0,
            "current_game": None
        }


@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    init_user(user_id)
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("🎮 Игры", "📊 Прогресс", "ℹ️ Помощь")
    
    bot.send_message(
        message.chat.id,
        f"🎉 Салам, {message.from_user.first_name}!\n\n"
        "Мен 'Адабий окуу' китебинин 82-123 беттерин окууга жардам берген ботмун!\n\n"
        "📚 Китеп боюнча кызыктуу оюндар:\n"
        "🧩 Викторина\n"
        "✏️ Какого слова не хватает?\n"
        "🎭 Угадай произведение\n\n"
        "Оюндарды тандоо үчүн '🎮 Игры' басыңыз!",
        reply_markup=markup
    )


@bot.message_handler(func=lambda message: message.text == "🎮 Игры")
def games_menu(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🧩 Викторина", callback_data="game_quiz"))
    markup.add(types.InlineKeyboardButton("✏️ Какого слова не хватает?", callback_data="game_fill"))
    markup.add(types.InlineKeyboardButton("🎭 Угадай произведение", callback_data="game_guess"))
    markup.add(types.InlineKeyboardButton("📖 Темы учебника", callback_data="themes"))
    
    bot.send_message(
        message.chat.id,
        "🎮 Оюн тандаңыз:\n\n"
        "🧩 Викторина - суроолорго жооп берүү\n"
        "✏️ Какого слова не хватает - туура сөздү табуу\n"
        "🎭 Угадай произведение - чыгарманы тааныш\n"
        "📖 Темы учебника - окуу материалы",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: call.data == "game_quiz")
def start_quiz(call):
    user_id = call.from_user.id
    init_user(user_id)
    user_data[user_id]["current_game"] = "quiz"
    user_data[user_id]["current_q"] = 0
    
    show_quiz_question(call.message.chat.id, user_id, 0)


def show_quiz_question(chat_id, user_id, q_index):
    if q_index >= len(QUIZ_QUESTIONS):
        score = user_data[user_id]["quiz_completed"]
        bot.send_message(
            chat_id,
            f"🎉 Викторина бүттү!\n\n"
            f"✅ Туура жооптор: {score}/{len(QUIZ_QUESTIONS)}\n"
            f"📊 Упайлар: +{score * 10}\n\n"
            "Дагы оюнду тандоо үчүн '🎮 Игры' басыңыз!"
        )
        user_data[user_id]["score"] += score * 10
        user_data[user_id]["current_game"] = None
        return
    
    question = QUIZ_QUESTIONS[q_index]
    markup = types.InlineKeyboardMarkup()
    
    for i, option in enumerate(question["options"]):
        markup.add(types.InlineKeyboardButton(
            option, 
            callback_data=f"quiz_{q_index}_{i}"
        ))
    
    bot.send_message(
        chat_id,
        f"❓ Суроо {q_index + 1}/{len(QUIZ_QUESTIONS)}\n\n"
        f"{question['question']}",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("quiz_"))
def check_quiz_answer(call):
    user_id = call.from_user.id
    _, q_index, answer = call.data.split("_")
    q_index = int(q_index)
    answer = int(answer)
    
    question = QUIZ_QUESTIONS[q_index]
    
    if answer == question["correct"]:
        user_data[user_id]["quiz_completed"] += 1
        bot.send_message(
            call.message.chat.id,
            f"✅ Туура!\n\n"
            f"💡 {question['explanation']}"
        )
    else:
        bot.send_message(
            call.message.chat.id,
            f"❌ Туура эмес.\n\n"
            f"Туура жооп: {question['options'][question['correct']]}\n\n"
            f"💡 {question['explanation']}"
        )
    
    # Следующий вопрос
    show_quiz_question(call.message.chat.id, user_id, q_index + 1)


@bot.callback_query_handler(func=lambda call: call.data == "game_fill")
def start_fill_game(call):
    user_id = call.from_user.id
    init_user(user_id)
    user_data[user_id]["current_game"] = "fill"
    user_data[user_id]["current_q"] = 0
    
    show_fill_question(call.message.chat.id, user_id, 0)


def show_fill_question(chat_id, user_id, q_index):
    if q_index >= len(FILL_BLANKS):
        score = user_data[user_id]["fill_completed"]
        bot.send_message(
            chat_id,
            f"🎉 Оюн бүттү!\n\n"
            f"✅ Туура жооптор: {score}/{len(FILL_BLANKS)}\n"
            f"📊 Упайлар: +{score * 10}\n\n"
            "Дагы оюнду тандоо үчүн '🎮 Игры' басыңыз!"
        )
        user_data[user_id]["score"] += score * 10
        user_data[user_id]["current_game"] = None
        return
    
    question = FILL_BLANKS[q_index]
    markup = types.InlineKeyboardMarkup()
    
    for i, option in enumerate(question["options"]):
        markup.add(types.InlineKeyboardButton(
            option,
            callback_data=f"fill_{q_index}_{i}"
        ))
    
    bot.send_message(
        chat_id,
        f"✏️ {q_index + 1}/{len(FILL_BLANKS)}\n\n"
        f"Туура сөздү тандаңыз:\n\n"
        f"'{question['text']}'",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("fill_"))
def check_fill_answer(call):
    user_id = call.from_user.id
    _, q_index, answer = call.data.split("_")
    q_index = int(q_index)
    answer = int(answer)
    
    question = FILL_BLANKS[q_index]
    
    if question["options"][answer] == question["answer"]:
        user_data[user_id]["fill_completed"] += 1
        bot.send_message(
            call.message.chat.id,
            f"✅ Туура!\n\n"
            f"📝 {question['text'].replace('____', question['answer'])}"
        )
    else:
        bot.send_message(
            call.message.chat.id,
            f"❌ Туура эмес.\n\n"
            f"Туура жооп: {question['answer']}\n\n"
            f"📝 {question['text'].replace('____', question['answer'])}"
        )
    
    show_fill_question(call.message.chat.id, user_id, q_index + 1)


@bot.callback_query_handler(func=lambda call: call.data == "game_guess")
def start_guess_game(call):
    user_id = call.from_user.id
    init_user(user_id)
    user_data[user_id]["current_game"] = "guess"
    user_data[user_id]["current_q"] = 0
    
    show_guess_question(call.message.chat.id, user_id, 0)


def show_guess_question(chat_id, user_id, q_index):
    if q_index >= len(GUESS_WORK):
        score = user_data[user_id]["guess_completed"]
        bot.send_message(
            chat_id,
            f"🎉 Оюн бүттү!\n\n"
            f"✅ Туура жооптор: {score}/{len(GUESS_WORK)}\n"
            f"📊 Упайлар: +{score * 15}\n\n"
            "Дагы оюнду тандоо үчүн '🎮 Игры' басыңыз!"
        )
        user_data[user_id]["score"] += score * 15
        user_data[user_id]["current_game"] = None
        return
    
    work = GUESS_WORK[q_index]
    
    if "quote" in work:
        text = f"🎭 {q_index + 1}/{len(GUESS_WORK)}\n\n"\
               f"Бул саптар кайсы чыгармадан?\n\n"\
               f"'{work['quote']}'"
    else:
        text = f"🎭 {q_index + 1}/{len(GUESS_WORK)}\n\n"\
               f"Бул кайсы чыгарма?\n\n"\
               f"{work['description']}"
    
    bot.send_message(chat_id, text)
    bot.send_message(
        chat_id,
        "Чыгарманын аталышын жазыңыз:"
    )


@bot.message_handler(func=lambda message: message.from_user.id in user_data and 
                     user_data[message.from_user.id].get("current_game") == "guess")
def check_guess_answer(message):
    user_id = message.from_user.id
    q_index = user_data[user_id]["current_q"]
    
    if q_index >= len(GUESS_WORK):
        return
    
    work = GUESS_WORK[q_index]
    user_answer = message.text.lower().strip()
    correct_title = work["title"].lower()
    
    if user_answer in correct_title or correct_title in user_answer:
        user_data[user_id]["guess_completed"] += 1
        response = f"✅ Туура!\n\n"\
                   f"📖 Чыгарма: {work['title']}\n"
        if "author" in work:
            response += f"✍️ Автор: {work['author']}"
        bot.send_message(message.chat.id, response)
    else:
        response = f"❌ Туура эмес.\n\n"\
                   f"Туура жооп: {work['title']}\n"
        if "author" in work:
            response += f"✍️ Автор: {work['author']}"
        bot.send_message(message.chat.id, response)
    
    user_data[user_id]["current_q"] += 1
    show_guess_question(message.chat.id, user_id, q_index + 1)


@bot.callback_query_handler(func=lambda call: call.data == "themes")
def show_themes(call):
    themes_text = "📖 Окуу материалдары (82-123 беттер):\n\n"\
                  "1️⃣ МЕНИН КЫМБАТ ДОСУМ - КИТЕП\n"\
                  "• Жакшы китеп (Б. Асаналиев)\n"\
                  "• Эң мыкты дос\n"\
                  "• Китептин душманы (А. Осмонов)\n\n"\
                  "2️⃣ МЕКЕНИМ - АЛТЫН ТУРАГЫМ\n"\
                  "• Ала-Тоо - Ата Журтубуз\n"\
                  "• Туулган жер (Т. Касымбеков)\n"\
                  "• Эне жана бейиштин мөмөсү (уламыш)\n\n"\
                  "3️⃣ ЭР ЭМГЕГИН ЖЕР ЖЕБЕЙТ\n"\
                  "• Коңур күз (М. Алыбаев)\n"\
                  "• Кумурска менен жалкоо (жомок)\n"\
                  "• Нан\n"\
                  "• Баба дыйкан (К. Жуманазаров)\n\n"\
                  "4️⃣ ЖАРАТЫЛЫШТЫ КОРГОО\n"\
                  "• Дарак ыйлайбы?\n"\
                  "• Балапан (Д. Сулайманов)\n"\
                  "• Ак куулар (И. Исаков)"
    
    bot.send_message(call.message.chat.id, themes_text)


@bot.message_handler(func=lambda message: message.text == "📊 Прогресс")
def show_progress(message):
    user_id = message.from_user.id
    init_user(user_id)
    
    data = user_data[user_id]
    
    progress_text = f"📊 Сиздин натыйжаңыз:\n\n"\
                    f"🏆 Жалпы упайлар: {data['score']}\n"\
                    f"🧩 Викторина: {data['quiz_completed']}/{len(QUIZ_QUESTIONS)}\n"\
                    f"✏️ Сөз табуу: {data['fill_completed']}/{len(FILL_BLANKS)}\n"\
                    f"🎭 Чыгарма таануу: {data['guess_completed']}/{len(GUESS_WORK)}\n\n"
    
    total_possible = len(QUIZ_QUESTIONS) + len(FILL_BLANKS) + len(GUESS_WORK)
    total_completed = data['quiz_completed'] + data['fill_completed'] + data['guess_completed']
    percent = int((total_completed / total_possible) * 100)
    
    progress_text += f"📈 Аткарылды: {percent}%\n\n"
    
    if percent < 30:
        progress_text += "💪 Улантыңыз! Жакшы баштоо - ишти жарымы!"
    elif percent < 70:
        progress_text += "👍 Мыкты! Улам алга!"
    else:
        progress_text += "🌟 Сонун! Сиз чыныгы билгич!"
    
    bot.send_message(message.chat.id, progress_text)


@bot.message_handler(func=lambda message: message.text == "ℹ️ Помощь")
def show_help(message):
    help_text = "ℹ️ Жардам:\n\n"\
                "🎮 Игры - оюндарды баштоо\n"\
                "📊 Прогресс - натыйжаларды көрүү\n\n"\
                "📚 Бот 'Адабий окуу' китебинин 82-123 беттерин окууга жардам берет.\n\n"\
                "Оюндар:\n"\
                "🧩 Викторина - чыгармалар боюнча суроолор\n"\
                "✏️ Какого слова не хватает - туура сөздү табуу\n"\
                "🎭 Угадай произведение - чыгарманы тааныш\n\n"\
                "Ийгилик тилейбиз! 📖✨"
    
    bot.send_message(message.chat.id, help_text)


# Запуск бота
if __name__ == "__main__":
    print("🤖 Бот иштеп баштады...")
    bot.polling(none_stop=True)
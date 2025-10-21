# WARM TATTOO HOUSE Telegram Bot

import asyncio
import csv
import os
from datetime import datetime
from typing import Optional

# ---- .env ----
from dotenv import load_dotenv
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

# aiogram v3.x
from aiogram import Bot, Dispatcher, F, types, Router
from aiogram.filters import CommandStart, Command
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.utils.markdown import hlink
from aiogram.enums import ChatType, ParseMode
from aiogram.client.default import DefaultBotProperties

# ======== Глобальные ========
ACTIVE_TICKETS: dict[int, int] = {}

# --- токен/чат менеджеров только из окружения (.env) ---
BOT_TOKEN = os.getenv("BOT_TOKEN")
MANAGER_CHAT_ID = int(os.getenv("MANAGER_CHAT_ID", "0"))

# CSV — рядом с кодом (или перезапиши в .env переменной LEADS_CSV)
LEADS_CSV = os.getenv("LEADS_CSV", os.path.join(BASE_DIR, "leads.csv"))

# ---------- Texts ----------
T = {
    1: "Привет, на связи {link}🖤\nМы — самая тёплая тату-студия. Создаём не просто татуировки, а вашу уверенность и историю на долгие годы в атмосфере уюта и заботы.",
    2: "Что вы бы хотели сделать?",
    3: "Отлично, вы обратились по адресу!\nВ нашей команде работают настоящие профессионалы, которые создадут для вас ту самую татуировку!\n\nПожалуйста, расскажите, на какое место вы хотели бы расположить тату?",
    4: "Мы очень ценим ваше доверие! Добро пожаловать в нашу команду!\n\nУже есть опыт в профессии?",
    5: "Пожалуйста, выберите услугу:",
    6: "Отлично! В каком размере вы хотели бы сделать татуировку (примерно)?",
    7: "Замечательно! Наш менеджер свяжется с вами в ближайшее время и ответит на все ваши вопросы!\n\n(менеджеры работают ежедневно с 09:00 до 20:00)",
    8: "Супер! Какой перманент хотели бы сделать?",
    9: "Поняла вас! Спасибо, что выбрали нашу студию! Что хотели бы удалить?",
    10: "Прекрасно, мы будем очень рады вам и вашим клиентам!\nПередали вашу заявку менеджеру, совсем скоро свяжемся с вами, чтобы забронировать за вами нужную дату.\n\n(менеджеры работают ежедневно с 09:00 до 20:00)",
    11: "Хорошо! Уже знаете, какую татуировку хотели бы сделать?",
    12: "Поняла вас! Уже делали перманентный макияж ранее, или это будет ваш первый опыт?",
    13: "Хорошо! Скажите, пожалуйста, уже знакомы с процедурой лазерного удаления?",
    14: "Пожалуйста, прикрепите фотографию или опишите словами свою идею.",
    15: "Хорошо, тогда к диалогу сейчас присоединится наш менеджер!\n\n(менеджеры работают ежедневно с 09:00 до 20:00)",
    16: "Хорошо, тогда к диалогу сейчас присоединится наш менеджер и подберёт для вас удобное время для процедуры!\nЕсли есть какие-то вопросы — задавайте! С удовольствием на них ответим, как только менеджер подойдёт.\n\n(менеджеры работают ежедневно с 09:00 до 20:00)",
    17: "Поняла, огромное спасибо за ваше доверие! Тогда сейчас подключу менеджера, чтобы мы могли подробно проконсультировать вас по процедуре.\n\n(менеджеры работают ежедневно с 09:00 до 20:00)",
    18: "Это отлично! Отправьте, пожалуйста, фотографию татуировки, которую хотели бы удалить, или просто расскажите о ней чуть подробнее (место/размер).",
    19: "Поняла вас! Отправьте, пожалуйста, фотографию татуировки, которую хотели бы удалить, или просто расскажите о ней чуть подробнее (место/размер).",
    20: "Благодарю вас! Зову менеджера, чтобы он безошибочно оценил масштаб работы!\n\n(менеджеры работают ежедневно с 09:00 до 20:00)",
    21: "Благодарю вас! Подключаю к диалогу менеджера, чтобы он подобрал для вас удобное время для записи.\n\n(менеджеры работают ежедневно с 09:00 до 20:00)",
    22: "Благодарю вас! Подключаю к диалогу менеджера, чтобы мы согласовали дату для первичной консультации со специалистом и процедуры!\n\n(менеджеры работают ежедневно с 09:00 до 20:00)",
}

STUDIO_LINK = hlink("WARM TATTOO HOUSE", "https://t.me/warm_tattoo_house")

# ---------- Keyboards ----------
def main_menu_kb():
    kb = [
        [types.KeyboardButton(text="Записаться на тату")],
        [types.KeyboardButton(text="Перманентный макияж")],
        [types.KeyboardButton(text="Лазерное удаление")],
        [types.KeyboardButton(text="Я мастер — хочу работать")],
        [types.KeyboardButton(text="Связаться с менеджером")]
    ]
    return types.ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

def yes_no_kb():
    return types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="Да"), types.KeyboardButton(text="Нет")],
            [types.KeyboardButton(text="◀︎ Назад в меню")]
        ],
        resize_keyboard=True
    )

def back_menu_kb():
    return types.ReplyKeyboardMarkup(
        keyboard=[[types.KeyboardButton(text="◀︎ Назад в меню")]],
        resize_keyboard=True
    )

def permanent_types_kb():
    kb = [
        [types.KeyboardButton(text="Брови"), types.KeyboardButton(text="Губы")],
        [types.KeyboardButton(text="Межресничка/стрелка")],
        [types.KeyboardButton(text="Другое перманент")],
        [types.KeyboardButton(text="◀︎ Назад в меню")]
    ]
    return types.ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

# ---------- FSM ----------
class Flow(StatesGroup):
    menu = State()
    tattoo_place = State()
    tattoo_size = State()
    tattoo_idea = State()

    permanent_choose = State()
    permanent_experience = State()
    permanent_connect = State()

    removal_what = State()
    removal_photo = State()

    master_experience = State()
    master_connect = State()

# ---------- Helpers ----------
def ensure_csv():
    # если указан путь с папкой — создаём её
    d = os.path.dirname(LEADS_CSV)
    if d:
        os.makedirs(d, exist_ok=True)
    if not os.path.exists(LEADS_CSV):
        with open(LEADS_CSV, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["datetime", "user_id", "username", "first_name", "last_name", "flow", "data"])

def save_lead_row(user: types.User, flow: str, data: dict):
    ensure_csv()
    with open(LEADS_CSV, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow([
            datetime.now().isoformat(timespec="seconds"),
            user.id,
            user.username or "",
            user.first_name or "",
            user.last_name or "",
            flow,
            str(data)
        ])

def user_ref(user: types.User) -> str:
    name = (user.full_name or "").strip()
    uname = f"@{user.username}" if user.username else ""
    return f"{name} {uname}".strip()

async def notify_manager(
    bot: Bot,
    text: str,
    entities: Optional[list[types.MessageEntity]] = None,
    client_chat_id: Optional[int] = None
):
    if not MANAGER_CHAT_ID:
        return
    msg = await bot.send_message(
        chat_id=MANAGER_CHAT_ID,
        text=text,
        entities=entities,
        disable_web_page_preview=True
    )
    if client_chat_id is not None:
        ACTIVE_TICKETS[msg.message_id] = client_chat_id
    return msg

# ---------- Bot setup ----------
dp = Dispatcher(storage=MemoryStorage())

# Роутер: только ЛИЧКА
user = Router()
user.message.filter(F.chat.type == ChatType.PRIVATE)

# === Старт/меню ===
@user.message(CommandStart())
async def on_start(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer(T[1].format(link=STUDIO_LINK), parse_mode="HTML", reply_markup=main_menu_kb())
    await m.answer(T[2], reply_markup=main_menu_kb())
    await state.set_state(Flow.menu)

@user.message(Command("menu"))
async def on_menu(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer("Главное меню:", reply_markup=main_menu_kb())
    await state.set_state(Flow.menu)

@user.message(Command("id"))
async def on_id(m: types.Message):
    await m.answer(f"Ваш chat_id: <code>{m.chat.id}</code>", parse_mode="HTML")

# === Меню ===
@user.message(Flow.menu, F.text == "Записаться на тату")
async def go_tattoo(m: types.Message, state: FSMContext):
    await m.answer(T[3], reply_markup=back_menu_kb())
    await state.set_state(Flow.tattoo_place)

@user.message(Flow.menu, F.text == "Перманентный макияж")
async def go_perm(m: types.Message, state: FSMContext):
    await m.answer(T[8], reply_markup=permanent_types_kb())
    await state.set_state(Flow.permanent_choose)

@user.message(Flow.menu, F.text == "Лазерное удаление")
async def go_removal(m: types.Message, state: FSMContext):
    await m.answer(T[9], reply_markup=back_menu_kb())
    await state.set_state(Flow.removal_what)

@user.message(Flow.menu, F.text == "Я мастер — хочу работать")
async def go_master(m: types.Message, state: FSMContext):
    await m.answer(T[4], reply_markup=yes_no_kb())
    await state.set_state(Flow.master_experience)

@user.message(Flow.menu, F.text == "Связаться с менеджером")
async def go_manager(m: types.Message, state: FSMContext):
    await m.answer(T[15], reply_markup=main_menu_kb())
    await notify_manager(
        m.bot,
        f"🔔 Клиент хочет связаться с менеджером: {user_ref(m.from_user)} (id {m.from_user.id})\n\n"
        f"Ответьте РЕПЛАЕМ на это сообщение — клиент получит ваш ответ.\nЧтобы закрыть диалог, ответьте /close",
        client_chat_id=m.chat.id
    )
    save_lead_row(m.from_user, "contact_manager", {})
    await state.set_state(Flow.menu)

@user.message(F.text == "◀︎ Назад в меню")
async def back_to_menu(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer("Главное меню:", reply_markup=main_menu_kb())
    await state.set_state(Flow.menu)

# === Tattoo flow ===
@user.message(Flow.tattoo_place, F.text)
async def tattoo_place(m: types.Message, state: FSMContext):
    await state.update_data(tattoo_place=m.text.strip())
    await m.answer(T[6], reply_markup=back_menu_kb())
    await state.set_state(Flow.tattoo_size)

@user.message(Flow.tattoo_size, F.text)
async def tattoo_size(m: types.Message, state: FSMContext):
    await state.update_data(tattoo_size=m.text.strip())
    await m.answer(T[11] + "\n\n" + T[14], reply_markup=back_menu_kb())
    await state.set_state(Flow.tattoo_idea)

@user.message(Flow.tattoo_idea, F.photo | F.text)
async def tattoo_idea(m: types.Message, state: FSMContext):
    data = await state.get_data()
    photo_file_id = m.photo[-1].file_id if m.photo else None
    idea = "(фото)" if photo_file_id else (m.text.strip() if m.text else "(пусто)")

    payload = {
        "service": "tattoo",
        "place": data.get("tattoo_place"),
        "size": data.get("tattoo_size"),
        "idea": idea,
        "photo": bool(photo_file_id)
    }
    save_lead_row(m.from_user, "tattoo", payload)

    txt = (
        "📝 Новая заявка на тату:\n"
        f"• Клиент: {user_ref(m.from_user)} (id {m.from_user.id})\n"
        f"• Место: {payload['place']}\n"
        f"• Размер: {payload['size']}\n"
        f"• Идея: {payload['idea']}\n\n"
        "Ответьте РЕПЛАЕМ на это сообщение — клиент получит ваш ответ.\nЧтобы закрыть диалог, ответьте /close"
    )
    msg = await notify_manager(m.bot, txt, client_chat_id=m.chat.id)
    if photo_file_id and MANAGER_CHAT_ID:
        try:
            await m.bot.send_photo(int(MANAGER_CHAT_ID), photo_file_id, caption=f"Референс от клиента (к заявке #{msg.message_id})")
        except Exception as e:
            print("Photo forward error:", e)

    await m.answer(T[7], reply_markup=main_menu_kb())
    await state.clear()
    await state.set_state(Flow.menu)

# === Permanent flow ===
@user.message(Flow.permanent_choose, F.text)
async def permanent_choose(m: types.Message, state: FSMContext):
    choice = m.text.strip()
    if choice == "◀︎ Назад в меню":
        return await back_to_menu(m, state)
    await state.update_data(permanent_type=choice)
    await m.answer(T[12], reply_markup=yes_no_kb())
    await state.set_state(Flow.permanent_experience)

@user.message(Flow.permanent_experience, F.text.in_(["Да", "Нет"]))
async def permanent_experience(m: types.Message, state: FSMContext):
    await state.update_data(permanent_experience=m.text.strip())
    await m.answer(T[16], reply_markup=main_menu_kb())
    data = await state.get_data()
    payload = {
        "service": "permanent",
        "type": data.get("permanent_type"),
        "experience_before": data.get("permanent_experience")
    }
    save_lead_row(m.from_user, "permanent", payload)
    txt = (
        "📝 Заявка на перманент:\n"
        f"• Клиент: {user_ref(m.from_user)} (id {m.from_user.id})\n"
        f"• Вид перманента: {payload['type']}\n"
        f"• Опыт ранее: {payload['experience_before']}\n\n"
        "Ответьте РЕПЛАЕМ на это сообщение — клиент получит ваш ответ.\nЧтобы закрыть диалог, ответьте /close"
    )
    await notify_manager(m.bot, txt, client_chat_id=m.chat.id)
    await state.clear()
    await state.set_state(Flow.menu)

@user.message(Flow.permanent_experience)
async def permanent_experience_other(m: types.Message, state: FSMContext):
    await m.answer("Пожалуйста, выберите «Да» или «Нет».", reply_markup=yes_no_kb())

# === Removal flow ===
@user.message(Flow.removal_what, F.text)
async def removal_what(m: types.Message, state: FSMContext):
    await state.update_data(removal_what=m.text.strip())
    await m.answer(T[18], reply_markup=back_menu_kb())
    await state.set_state(Flow.removal_photo)

@user.message(Flow.removal_photo, F.photo | F.text)
async def removal_photo(m: types.Message, state: FSMContext):
    data = await state.get_data()
    photo_file_id = m.photo[-1].file_id if m.photo else None
    desc = "(фото)" if photo_file_id else (m.text.strip() if m.text else "(пусто)")
    payload = {
        "service": "removal",
        "what": data.get("removal_what"),
        "details": desc,
        "photo": bool(photo_file_id)
    }
    save_lead_row(m.from_user, "removal", payload)
    txt = (
        "📝 Заявка на лазерное удаление:\n"
        f"• Клиент: {user_ref(m.from_user)} (id {m.from_user.id})\n"
        f"• Что удалять: {payload['what']}\n"
        f"• Детали: {payload['details']}\n\n"
        "Ответьте РЕПЛАЕМ на это сообщение — клиент получит ваш ответ.\nЧтобы закрыть диалог, ответьте /close"
    )
    msg = await notify_manager(m.bot, txt, client_chat_id=m.chat.id)
    if photo_file_id and MANAGER_CHAT_ID:
        try:
            await m.bot.send_photo(int(MANAGER_CHAT_ID), photo_file_id, caption=f"Фото для удаления (к заявке #{msg.message_id})")
        except Exception as e:
            print("Photo forward error:", e)
    await m.answer(T[20], reply_markup=main_menu_kb())
    await state.clear()
    await state.set_state(Flow.menu)

# === Master flow ===
@user.message(Flow.master_experience, F.text.in_(["Да", "Нет"]))
async def master_experience(m: types.Message, state: FSMContext):
    await state.update_data(master_experience=m.text.strip())
    await m.answer(T[10], reply_markup=main_menu_kb())
    payload = {"service": "become_master", "experience": m.text.strip()}
    save_lead_row(m.from_user, "become_master", payload)
    txt = (
        "📝 Кандидат в мастера:\n"
        f"• Соискатель: {user_ref(m.from_user)} (id {m.from_user.id})\n"
        f"• Опыт: {payload['experience']}\n\n"
        "Ответьте РЕПЛАЕМ на это сообщение — соискатель получит ваш ответ.\nЧтобы закрыть диалог, ответьте /close"
    )
    await notify_manager(m.bot, txt, client_chat_id=m.chat.id)
    await state.clear()
    await state.set_state(Flow.menu)

@user.message(Flow.master_experience)
async def master_experience_other(m: types.Message, state: FSMContext):
    await m.answer("Пожалуйста, выберите «Да» или «Нет».", reply_markup=yes_no_kb())

# === Fallback (личка) ===
@user.message(F.text)
async def fallback_text(m: types.Message, state: FSMContext):
    await m.answer("Я вас понял. Давайте вернёмся в меню и продолжим.", reply_markup=main_menu_kb())
    await state.set_state(Flow.menu)

# Подключаем «личный» роутер
dp.include_router(user)

# === Глушитель для групп: бот молчит в группах ===
@dp.message(F.chat.type.in_({ChatType.GROUP, ChatType.SUPERGROUP}))
async def _ignore_groups(_):
    return

# === Реле ответов менеджеров (реплай в группе MANAGER_CHAT_ID) ===
@dp.message()
async def relay_from_managers(m: types.Message):
    if m.chat.id != MANAGER_CHAT_ID:
        return
    if not m.reply_to_message:
        return

    me = await m.bot.get_me()
    src = m.reply_to_message.from_user
    # отвечаем только на карточку БОТА
    if not (src and src.is_bot and src.id == me.id):
        return

    ticket_msg_id = m.reply_to_message.message_id
    client_id = ACTIVE_TICKETS.get(ticket_msg_id)
    if not client_id:
        await m.reply("⚠️ Это не карточка активной заявки. Ответьте реплаем на зелёную карточку (сообщение бота).")
        return

    # Закрытие диалога
    if m.text and m.text.strip().lower().startswith("/close"):
        ACTIVE_TICKETS.pop(ticket_msg_id, None)
        await m.reply("✅ Диалог закрыт.")
        try:
            await m.bot.send_message(client_id, "Диалог с менеджером завершён. Если появятся вопросы — напишите нам ещё раз 🖤")
        except Exception:
            pass
        return

    # Реле типов сообщений
    try:
        if m.text:
            await m.bot.send_message(client_id, f"Менеджер:\n{m.text}")
        elif m.photo:
            await m.bot.send_photo(client_id, m.photo[-1].file_id, caption=m.caption or "")
        elif m.document:
            await m.bot.send_document(client_id, m.document.file_id, caption=m.caption or "")
        elif m.voice:
            await m.bot.send_voice(client_id, m.voice.file_id, caption=m.caption or "")
        elif m.video:
            await m.bot.send_video(client_id, m.video.file_id, caption=m.caption or "")
        else:
            await m.reply("⚠️ Этот тип сообщения клиенту не отправляю.")
            return
        await m.reply("✅ Отправлено клиенту.")
    except Exception as e:
        await m.reply(f"❌ Не смог отправить клиенту: {e}")

# ---------- Runner ----------
async def main():
    # Ранняя проверка токена, чтобы сразу получить понятную ошибку
    if not BOT_TOKEN or ":" not in BOT_TOKEN:
        raise RuntimeError(
            "BOT_TOKEN не задан или задан неверно. "
            "Создай файл /tattoo_bot/.env и добавь строку BOT_TOKEN=..."
        )
    bot = Bot(BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print("Bot stopped.")

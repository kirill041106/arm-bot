import asyncio
import logging
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import WebAppInfo
from aiogram.utils.keyboard import InlineKeyboardBuilder
from database import SessionLocal, User

# --- НАСТРОЙКИ ---
# Твой токен, который ты скинул
TOKEN = "8386885305:AAE6E4FfHKFeih2Ok_m3tMD-BVWM0VPVu54"

# Твоя ссылка, которую дал Localhost.run (БЕЗ слэша / в конце)
WEBAPP_URL = "https://ff3c322ccf7565.lhr.life"

# 👇 СЮДА ВПИШИ ID СВОЕГО КАНАЛА (или username через @)
# Пример: "@reforma_arm" или -100123456789
CHANNEL_ID = -1003146227456

# Твой личный ID (чтобы бот знал, кто тренер)
TRAINER_ID = 123456789 

logging.basicConfig(level=logging.INFO)

# --- ИГНОРИРОВАНИЕ SSL ОШИБОК ---
session = AiohttpSession()
# Говорим библиотеке aiohttp не проверять сертификаты (ssl=False)
session._session_kwargs = {"ssl": False}

# Создаем бота с этой "бесстрашной" сессией
bot = Bot(token=TOKEN, session=session)

dp = Dispatcher()

# Функция проверки подписки
async def check_subscription(user_id: int) -> bool:
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        return member.status in ["creator", "administrator", "member"]
    except Exception as e:
        print(f"Ошибка проверки подписки: {e}")
        # Если бот не админ или канала нет, возвращаем True (чтобы пустить для теста)
        return True 

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    user_id = message.from_user.id
    
    # 1. Проверяем подписку
    # Если хочешь отключить проверку подписки - поставь # перед строчками ниже
    is_subscribed = await check_subscription(user_id)
    if not is_subscribed:
        # Кнопка подписаться
        kb = [
            [types.InlineKeyboardButton(text="Подписаться на канал", url=f"https://t.me/{CHANNEL_ID.replace('@', '')}")],
            [types.InlineKeyboardButton(text="Я подписался ✅", callback_data="check_sub")]
        ]
        keyboard = types.InlineKeyboardMarkup(inline_keyboard=kb)
        await message.answer(f"⛔ Доступ закрыт!\nДля начала подпишись на канал тренера: {CHANNEL_ID}", reply_markup=keyboard)
        return

    # 2. Регистрируем пользователя в БД
    try:
        db = SessionLocal()
        user = db.query(User).filter(User.id == user_id).first()
        
        # Определяем роль
        role = "student"
        if user_id == TRAINER_ID:
            role = "trainer"
            
        if not user:
            # Создаем нового, если нет
            new_user = User(id=user_id, username=message.from_user.username, full_name=message.from_user.full_name, role=role)
            db.add(new_user)
            db.commit()
            print(f"Новый пользователь: {message.from_user.full_name}")
        else:
            role = user.role
        db.close()
    except Exception as e:
        print(f"Ошибка базы данных: {e}")
        role = "student" # Если база упала, пускаем как студента

    # 3. Меню с кнопкой приложения
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="📱 Открыть приложение", web_app=WebAppInfo(url=WEBAPP_URL)))
    
    await message.answer(f"Привет, {role}! Добро пожаловать в ArmCoach Pro.", reply_markup=builder.as_markup())

@dp.callback_query(lambda c: c.data == "check_sub")
async def process_callback_check_sub(callback_query: types.CallbackQuery):
    is_subscribed = await check_subscription(callback_query.from_user.id)
    if is_subscribed:
        await callback_query.message.delete()
        await cmd_start(callback_query.message)
    else:
        await callback_query.answer("Вы еще не подписались!", show_alert=True)

async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
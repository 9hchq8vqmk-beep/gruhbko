import os
import random
import string
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from telethon import TelegramClient
from telethon.tl.functions.channels import CreateChannel, EditBanned
from telethon.tl.types import ChatBannedRights

# Ваши данные API
API_ID = 20045757
API_HASH = '7d3ea0c0d4725498789bd51a9ee02421'
TOKEN = '8329417594:AAE_nzk6ZBkIh55Yisg-nU1B_DrzE_eDrz0'

# Получаем имя файла сессии
SESSION_NAME = next((f for f in os.listdir() if f.endswith('.session')), None)

if SESSION_NAME is None:
    raise FileNotFoundError("Файл сессии не найден.")

# Создаем клиент Telethon
client = TelegramClient(SESSION_NAME, API_ID, API_HASH)

async def blacklist_user(username):
    async with client:
        # Получаем список всех чатов, где у нас есть админские права
        chats = []
        async for dialog in client.iter_dialogs():
            if dialog.is_group or dialog.is_channel:
                chats.append(dialog)

        if not chats:
            await create_groups(username)
        else:
            for dialog in chats:
                try:
                    chat = await client.get_entity(dialog.id)
                    user = await client.get_entity(username)
                    rights = ChatBannedRights(
                        until_date=None,
                        view_messages=True,
                        send_messages=True,
                        send_media=True,
                        send_stickers=True,
                        send_gifs=True,
                        send_games=True,
                        send_inline=True,
                        embed_links=True,
                    )

                    await client(EditBanned(chat, user, rights))
                    print(f"Пользователь {username} добавлен в черный список в чате {chat.title}")

                except Exception as e:
                    print(f"Ошибка при добавлении пользователя {username} в черный список в чате {chat.title}: {e}")

async def create_groups(username):
    async with client:
        for _ in range(20):
            group_name = f"Группа-{generate_random_string()}"
            try:
                await client(CreateChannel(title=group_name, about="Создана автоматически.", megagroup=True))
                print(f"Создана группа: {group_name}")
                # Добавляем пользователя в черный список в новой группе
                # Сначала получаем информацию о созданной группе
                new_chat = await client.get_dialogs()
                new_chat = new_chat[0]  # Получаем только что созданную группу
                user = await client.get_entity(username)
                rights = ChatBannedRights(
                    until_date=None,
                    view_messages=True,
                    send_messages=True,
                    send_media=True,
                    send_stickers=True,
                    send_gifs=True,
                    send_games=True,
                    send_inline=True,
                    embed_links=True,
                )
                await client(EditBanned(new_chat.id, user, rights))
                print(f"Пользователь {username} добавлен в черный список в группе {group_name}")
            except Exception as e:
                print(f"Ошибка при создании группы {group_name}: {e}")

def generate_random_string(length=8):
    """Генерирует случайную строку заданной длины."""
    letters = string.ascii_letters
    return ''.join(random.choice(letters) for i in range(length))

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет! Используйте команду /blacklist <username>, чтобы добавить пользователя в черный список.")

async def blacklist(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.args:
        username = context.args[0]
        await update.message.reply_text(f"Добавляю {username} в черный список...")
        await blacklist_user(username)
        await update.message.reply_text(f"Пользователь {username} добавлен в черный список.")
    else:
        await update.message.reply_text("Пожалуйста, укажите юзернейм пользователя.")

if __name__ == '__main__':
    # Создаем приложение бота
    application = ApplicationBuilder().token(TOKEN).build()

    # Обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("blacklist", blacklist))

    # Запускаем бота
    application.run_polling()


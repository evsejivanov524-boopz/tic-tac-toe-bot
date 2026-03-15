#!/usr/bin/env python3
"""
Telegram Bot for Tic-Tac-Toe Game
Author: Your Name
License: MIT
"""

import logging
import random
import asyncio
import os
import sys
from typing import Dict, Optional
from enum import Enum
from pathlib import Path

# Пытаемся импортировать dotenv, но не требуем его
try:
    from dotenv import load_dotenv
    # Загружаем .env файл, если он существует
    env_path = Path('.') / '.env'
    if env_path.exists():
        load_dotenv()
        print("✅ Загружен .env файл")
    else:
        print("ℹ️ Файл .env не найден, используем переменные окружения")
except ImportError:
    print("ℹ️ python-dotenv не установлен, используем только переменные окружения")
    pass

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Получаем токен из переменных окружения
BOT_TOKEN = os.environ.get('BOT_TOKEN')

if not BOT_TOKEN:
    print("\n❌ ОШИБКА: Токен бота не найден!")
    print("\n🔧 Как исправить:")
    print("1. Установите переменную окружения:")
    print("   export BOT_TOKEN=ваш_токен_здесь")
    print("\n2. Или создайте файл .env в корне проекта:")
    print("   echo 'BOT_TOKEN=ваш_токен_здесь' > .env")
    print("   pip install python-dotenv")
    print("\n3. Или передайте токен при запуске:")
    print("   BOT_TOKEN=ваш_токен_здесь python bot.py")
    sys.exit(1)

# Скрываем токен при выводе в лог
logger.info(f"✅ Бот запускается с токеном: {BOT_TOKEN[:5]}...{BOT_TOKEN[-5:]}")

# Константы для игры
class Player(Enum):
    X = "❌"
    O = "⭕"
    EMPTY = "⬜"

class GameMode(Enum):
    VS_BOT = "vs_bot"
    VS_FRIEND = "vs_friend"

# Хранилище игр
games: Dict[int, dict] = {}

def create_empty_board():
    """Создает пустую игровую доску"""
    return [[Player.EMPTY for _ in range(3)] for _ in range(3)]

def board_to_string(board):
    """Преобразует доску в строку для отображения"""
    result = ""
    for row in board:
        result += "".join([cell.value for cell in row]) + "\n"
    return result

def check_winner(board):
    """Проверяет, есть ли победитель"""
    # Проверка строк
    for row in board:
        if row[0] == row[1] == row[2] != Player.EMPTY:
            return row[0]
    
    # Проверка столбцов
    for col in range(3):
        if board[0][col] == board[1][col] == board[2][col] != Player.EMPTY:
            return board[0][col]
    
    # Проверка диагоналей
    if board[0][0] == board[1][1] == board[2][2] != Player.EMPTY:
        return board[0][0]
    if board[0][2] == board[1][1] == board[2][0] != Player.EMPTY:
        return board[0][2]
    
    return None

def is_board_full(board):
    """Проверяет, заполнена ли доска"""
    for row in board:
        if Player.EMPTY in row:
            return False
    return True

def get_empty_cells(board):
    """Возвращает список пустых клеток"""
    empty = []
    for i in range(3):
        for j in range(3):
            if board[i][j] == Player.EMPTY:
                empty.append((i, j))
    return empty

def bot_move(board):
    """Простой ИИ для бота"""
    empty = get_empty_cells(board)
    if empty:
        return random.choice(empty)
    return None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user = update.effective_user
    
    # Проверяем, где вызвана команда
    if update.message.chat.type == "private":
        # Личные сообщения - только информация о боте
        welcome_text = (
            f"👋 Привет, {user.first_name}!\n\n"
            "Я бот для игры в крестики-нолики. Вот что я умею:\n\n"
            "🎮 Играть в крестики-нолики:\n"
            "• С ботом\n"
            "• С другом\n\n"
            "📝 Для игры добавьте меня в группу!\n\n"
            "👉 Чтобы добавить меня в группу, нажми кнопку ниже!"
        )
        
        keyboard = [[InlineKeyboardButton(
            "➕ Добавить бота в группу",
            url=f"https://t.me/{context.bot.username}?startgroup=true"
        )]]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(welcome_text, reply_markup=reply_markup)
    
    else:
        # В группе - показываем информацию и кнопку для начала игры
        await show_group_start_menu(update, context)

async def show_group_start_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает меню в группе при команде /start"""
    chat_name = update.message.chat.title or "этом чате"
    
    info_text = (
        f"👋 Привет! Я бот для игры в крестики-нолики в {chat_name}!\n\n"
        "📋 **Доступные команды:**\n"
        "• /start - показать это меню\n"
        "• /game - начать новую игру\n\n"
        "🎮 **Как играть:**\n"
        "1. Нажмите кнопку 'Начать игру' или введите /game\n"
        "2. Выберите режим: с ботом или с другом\n"
        "3. Делайте ходы, нажимая на кнопки\n\n"
        "👥 **Игра с другом:**\n"
        "Первый игрок создает игру, второй присоединяется по кнопке"
    )
    
    keyboard = [[InlineKeyboardButton("🎮 Начать игру", callback_data="show_game_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        info_text,
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

async def game_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /game - сразу показывает меню выбора режима"""
    # Проверяем, что команда вызвана в группе
    if update.message.chat.type == "private":
        await update.message.reply_text(
            "❌ Игра доступна только в группах! Добавьте меня в группу и играйте там."
        )
        return
    
    await show_game_menu(update, context)

async def show_game_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает меню выбора режима игры"""
    keyboard = [
        [InlineKeyboardButton("🤖 Играть с ботом", callback_data="mode_vs_bot")],
        [InlineKeyboardButton("👥 Играть с другом", callback_data="mode_vs_friend")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "🎮 Выберите режим игры:",
        reply_markup=reply_markup
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик нажатий на кнопки"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    chat_id = query.message.chat_id
    user_id = query.from_user.id
    
    if data == "show_game_menu":
        # Показываем меню выбора режима игры
        keyboard = [
            [InlineKeyboardButton("🤖 Играть с ботом", callback_data="mode_vs_bot")],
            [InlineKeyboardButton("👥 Играть с другом", callback_data="mode_vs_friend")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.message.reply_text(
            "🎮 Выберите режим игры:",
            reply_markup=reply_markup
        )
    
    elif data.startswith("mode_"):
        # Выбор режима игры
        mode = data.replace("mode_", "")
        
        # Удаляем сообщение с меню
        await query.message.delete()
        
        if mode == "vs_bot":
            # Игра с ботом
            games[chat_id] = {
                "board": create_empty_board(),
                "current_turn": Player.X,
                "mode": GameMode.VS_BOT,
                "player_x": user_id,
                "player_o": "bot",
                "last_message_id": None,
                "bot_thinking": False,
                "game_started": True
            }
            await send_game_board(context, chat_id)
        
        elif mode == "vs_friend":
            # Игра с другом
            games[chat_id] = {
                "board": create_empty_board(),
                "current_turn": Player.X,
                "mode": GameMode.VS_FRIEND,
                "player_x": None,
                "player_o": None,
                "last_message_id": None,
                "bot_thinking": False,
                "game_started": False
            }
            
            keyboard = [[InlineKeyboardButton(
                "✅ Присоединиться к игре",
                callback_data="join_game"
            )]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            sent_message = await context.bot.send_message(
                chat_id=chat_id,
                text="🎮 Создана игра с другом!\n"
                     "Нажмите кнопку ниже, чтобы присоединиться:\n\n"
                     "👤 Первый игрок: ожидание...\n"
                     "👤 Второй игрок: ожидание...",
                reply_markup=reply_markup
            )
            games[chat_id]["last_message_id"] = sent_message.message_id
    
    elif data == "join_game":
        # Присоединение к игре
        if chat_id not in games:
            await query.message.reply_text("Игра не найдена!")
            return
        
        game = games[chat_id]
        
        # Проверяем, что это режим игры с другом
        if game["mode"] != GameMode.VS_FRIEND:
            await query.answer("Это не режим игры с другом!", show_alert=True)
            return
        
        # Проверяем, не начата ли уже игра
        if game["game_started"]:
            await query.answer("Игра уже начата!", show_alert=True)
            return
        
        # Присоединяем игрока
        if game["player_x"] is None:
            # Первый игрок (крестики)
            game["player_x"] = user_id
            await query.answer("Вы присоединились как ❌")
            
            # Обновляем сообщение
            await update_join_message(context, chat_id)
            
        elif game["player_o"] is None and user_id != game["player_x"]:
            # Второй игрок (нолики)
            game["player_o"] = user_id
            await query.answer("Вы присоединились как ⭕")
            
            # Удаляем сообщение с приглашением
            if game["last_message_id"]:
                try:
                    await context.bot.delete_message(chat_id, game["last_message_id"])
                except:
                    pass
            
            # Начинаем игру
            game["game_started"] = True
            game["current_turn"] = Player.X
            await send_game_board(context, chat_id)
            
        else:
            await query.answer("Нельзя присоединиться к игре!", show_alert=True)
    
    elif data.startswith("cell_"):
        # Ход в игре
        if chat_id not in games:
            await query.answer("Игра не найдена!", show_alert=True)
            return
        
        game = games[chat_id]
        
        # Проверяем, начата ли игра
        if not game.get("game_started", False):
            await query.answer("Игра еще не начата!", show_alert=True)
            return
        
        # Проверяем, не думает ли бот сейчас
        if game.get("bot_thinking", False):
            await query.answer("Бот сейчас думает, подождите...", show_alert=True)
            return
        
        _, row, col = data.split("_")
        row, col = int(row), int(col)
        
        # Проверяем, что клетка пуста
        if game["board"][row][col] != Player.EMPTY:
            await query.answer("Эта клетка уже занята!", show_alert=True)
            return
        
        # Проверяем, чей ход
        if game["current_turn"] == Player.X:
            if user_id != game["player_x"]:
                await query.answer("Сейчас не ваш ход!", show_alert=True)
                return
        else:  # Player.O
            if game["mode"] == GameMode.VS_BOT:
                if user_id != game["player_x"]:
                    await query.answer("Сейчас не ваш ход!", show_alert=True)
                    return
            else:  # VS_FRIEND
                if user_id != game["player_o"]:
                    await query.answer("Сейчас не ваш ход!", show_alert=True)
                    return
        
        # Делаем ход
        game["board"][row][col] = game["current_turn"]
        
        # Проверяем победу
        winner = check_winner(game["board"])
        if winner:
            # Удаляем игровое сообщение
            if game["last_message_id"]:
                try:
                    await context.bot.delete_message(chat_id, game["last_message_id"])
                except:
                    pass
            
            # Определяем победителя
            if winner == Player.X:
                winner_name = "❌ (Крестики)"
            else:
                winner_name = "⭕ (Нолики)"
            
            await context.bot.send_message(
                chat_id=chat_id,
                text=f"🏆 Победитель: {winner_name}!"
            )
            del games[chat_id]
            return
        elif is_board_full(game["board"]):
            # Удаляем игровое сообщение
            if game["last_message_id"]:
                try:
                    await context.bot.delete_message(chat_id, game["last_message_id"])
                except:
                    pass
            
            await context.bot.send_message(
                chat_id=chat_id,
                text="🤝 Ничья!"
            )
            del games[chat_id]
            return
        
        # Меняем игрока
        if game["current_turn"] == Player.X:
            game["current_turn"] = Player.O
        else:
            game["current_turn"] = Player.X
        
        await send_game_board(context, chat_id)
        
        # Если игра с ботом и теперь ход бота
        if (game["mode"] == GameMode.VS_BOT and 
            game["current_turn"] == Player.O):
            # Запускаем "думание" бота с задержкой
            asyncio.create_task(make_bot_move_with_delay(context, chat_id))
    
    elif data == "new_game":
        # Новая игра
        if chat_id in games:
            # Удаляем игровое сообщение
            if games[chat_id]["last_message_id"]:
                try:
                    await context.bot.delete_message(chat_id, games[chat_id]["last_message_id"])
                except:
                    pass
            del games[chat_id]
        
        # Показываем меню выбора режима
        keyboard = [
            [InlineKeyboardButton("🤖 Играть с ботом", callback_data="mode_vs_bot")],
            [InlineKeyboardButton("👥 Играть с другом", callback_data="mode_vs_friend")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await context.bot.send_message(
            chat_id=chat_id,
            text="🎮 Выберите режим игры:",
            reply_markup=reply_markup
        )

async def update_join_message(context: ContextTypes.DEFAULT_TYPE, chat_id: int):
    """Обновляет сообщение с приглашением присоединиться"""
    if chat_id not in games:
        return
    
    game = games[chat_id]
    
    # Получаем информацию об игроках
    player1_text = "ожидание..."
    player2_text = "ожидание..."
    
    if game["player_x"]:
        try:
            user = await context.bot.get_chat_member(chat_id, game["player_x"])
            player1_text = f"@{user.user.username}" if user.user.username else f"ID: {game['player_x']}"
        except:
            player1_text = f"ID: {game['player_x']}"
    
    if game["player_o"]:
        try:
            user = await context.bot.get_chat_member(chat_id, game["player_o"])
            player2_text = f"@{user.user.username}" if user.user.username else f"ID: {game['player_o']}"
        except:
            player2_text = f"ID: {game['player_o']}"
    
    # Создаем клавиатуру
    keyboard = []
    if game["player_o"] is None:
        keyboard.append([InlineKeyboardButton(
            "✅ Присоединиться к игре",
            callback_data="join_game"
        )])
    
    reply_markup = InlineKeyboardMarkup(keyboard) if keyboard else None
    
    # Обновляем сообщение
    try:
        await context.bot.edit_message_text(
            chat_id=chat_id,
            message_id=game["last_message_id"],
            text="🎮 Игра с другом:\n\n"
                 f"❌ Первый игрок: {player1_text}\n"
                 f"⭕ Второй игрок: {player2_text}\n\n"
                 + ("Нажмите кнопку, чтобы присоединиться!" if game["player_o"] is None else "Ожидание второго игрока..."),
            reply_markup=reply_markup
        )
    except Exception as e:
        logger.error(f"Ошибка при обновлении сообщения: {e}")

async def send_game_board(context: ContextTypes.DEFAULT_TYPE, chat_id: int):
    """Отправляет игровую доску"""
    if chat_id not in games:
        return
    
    game = games[chat_id]
    board = game["board"]
    
    # Удаляем предыдущее сообщение с доской
    if game["last_message_id"]:
        try:
            await context.bot.delete_message(chat_id, game["last_message_id"])
        except:
            pass
    
    # Создаем кнопки для доски
    keyboard = []
    for i in range(3):
        row = []
        for j in range(3):
            cell = board[i][j]
            if cell == Player.EMPTY and not game.get("bot_thinking", False):
                text = "⬜"
                callback_data = f"cell_{i}_{j}"
            else:
                text = cell.value
                callback_data = "noop"
            row.append(InlineKeyboardButton(text, callback_data=callback_data))
        keyboard.append(row)
    
    # Добавляем кнопку новой игры
    keyboard.append([InlineKeyboardButton("🔄 Новая игра", callback_data="new_game")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    # Определяем, чей ход и добавляем информацию об игроках
    if game["mode"] == GameMode.VS_BOT:
        players_info = "🤖 Игра с ботом"
        if game["current_turn"] == Player.X:
            turn_text = f"Ваш ход (❌)"
        else:
            if game.get("bot_thinking", False):
                turn_text = f"🤔 Бот думает... (⭕)"
            else:
                turn_text = f"Ход бота (⭕)"
    else:
        # Получаем имена игроков
        player1_name = "Игрок 1"
        player2_name = "Игрок 2"
        
        try:
            if game["player_x"]:
                user = await context.bot.get_chat_member(chat_id, game["player_x"])
                player1_name = f"@{user.user.username}" if user.user.username else f"Игрок {game['player_x']}"
        except:
            pass
            
        try:
            if game["player_o"]:
                user = await context.bot.get_chat_member(chat_id, game["player_o"])
                player2_name = f"@{user.user.username}" if user.user.username else f"Игрок {game['player_o']}"
        except:
            pass
        
        players_info = f"❌ {player1_name} vs ⭕ {player2_name}"
        
        if game["current_turn"] == Player.X:
            turn_text = f"Ход игрока ❌ ({player1_name})"
        else:
            turn_text = f"Ход игрока ⭕ ({player2_name})"
    
    # Отправляем новое сообщение с доской
    sent_message = await context.bot.send_message(
        chat_id=chat_id,
        text=f"{players_info}\n\n{turn_text}\n\n{board_to_string(board)}",
        reply_markup=reply_markup
    )
    
    # Сохраняем ID нового сообщения
    game["last_message_id"] = sent_message.message_id

async def make_bot_move_with_delay(context: ContextTypes.DEFAULT_TYPE, chat_id: int):
    """Делает ход бота с задержкой (эффект "думания")"""
    if chat_id not in games:
        return
    
    game = games[chat_id]
    
    # Устанавливаем флаг, что бот думает
    game["bot_thinking"] = True
    
    # Обновляем сообщение, чтобы показать "Бот думает..."
    await send_game_board(context, chat_id)
    
    # Задержка 0.5 секунды (эффект думания)
    await asyncio.sleep(0.5)
    
    # Проверяем, не завершилась ли игра за это время
    if chat_id not in games:
        return
    
    game = games[chat_id]
    
    # Делаем ход
    move = bot_move(game["board"])
    
    if move:
        row, col = move
        game["board"][row][col] = Player.O
        
        # Сбрасываем флаг думания
        game["bot_thinking"] = False
        
        # Проверяем победу бота
        winner = check_winner(game["board"])
        if winner:
            # Удаляем игровое сообщение
            if game["last_message_id"]:
                try:
                    await context.bot.delete_message(chat_id, game["last_message_id"])
                except:
                    pass
            
            await context.bot.send_message(
                chat_id=chat_id,
                text=f"🏆 Победитель: {winner.value} (бот)!"
            )
            del games[chat_id]
            return
        elif is_board_full(game["board"]):
            # Удаляем игровое сообщение
            if game["last_message_id"]:
                try:
                    await context.bot.delete_message(chat_id, game["last_message_id"])
                except:
                    pass
            
            await context.bot.send_message(
                chat_id=chat_id,
                text="🤝 Ничья!"
            )
            del games[chat_id]
            return
        
        # Меняем игрока обратно на человека
        game["current_turn"] = Player.X
        await send_game_board(context, chat_id)
    else:
        # Если ход не удался (нет свободных клеток), сбрасываем флаг
        game["bot_thinking"] = False

def main():
    """Запуск бота"""
    # Создаем приложение
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Добавляем обработчики
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("game", game_command))
    application.add_handler(CallbackQueryHandler(button_handler))
    
    # Запускаем бота
    print(f"\n{'='*50}")
    print("🚀 Бот для игры в крестики-нолики запущен!")
    print(f"🤖 Токен: {BOT_TOKEN[:5]}...{BOT_TOKEN[-5:]}")
    print("📝 Доступные команды:")
    print("   • /start - информация о боте")
    print("   • /game - начать игру (только в группах)")
    print(f"{'='*50}\n")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
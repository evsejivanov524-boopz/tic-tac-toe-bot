# 🤖 Telegram Bot for Tic-Tac-Toe (Крестики-нолики)

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/)
[![Telegram Bot](https://img.shields.io/badge/Telegram-Bot-blue)](https://core.telegram.org/bots)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Telegram бот для игры в крестики-нолики. Поддерживает игру с ботом и с другом в групповых чатах.

## 🎮 Возможности

- **Игра с ботом** - играйте против ИИ с эффектом "думания"
- **Игра с другом** - создавайте игру и приглашайте друзей присоединиться
- **Удобный интерфейс** - все управление через инлайн-кнопки
- **Автообновление** - бот удаляет старые сообщения, оставляя только актуальную доску
- **Детальная информация** - отображение текущего игрока и его хода

## 📋 Команды

### В личных сообщениях:
- `/start` - информация о боте и кнопка добавления в группу

### В групповых чатах:
- `/start` - подробная информация и кнопка начала игры
- `/game` - быстрое меню выбора режима игры

## 🚀 Установка и запуск

### Локальный запуск

1. **Клонируйте репозиторий**
```bash
git clone https://github.com/yourusername/tic-tac-toe-bot.git
cd tic-tac-toe-bot"# tictactoe-telegram-bot" 

## 🔐 Безопасность

**ВАЖНО**: Никогда не коммитьте файл `.env` в репозиторий! Он уже добавлен в `.gitignore`.

1. Скопируйте `.env.example` в `.env`
2. Заполните свой токен в `.env`
3. Никогда не делитесь файлом `.env`

## 🚀 Быстрый старт

```bash
# Клонировать репозиторий
git clone https://github.com/yourusername/tic-tac-toe-bot.git
cd tic-tac-toe-bot

# Создать файл с токеном
cp .env.example .env
# Отредактируйте .env и вставьте свой токен

# Установить зависимости
pip install -r requirements.txt

# Запустить бота
python bot.py

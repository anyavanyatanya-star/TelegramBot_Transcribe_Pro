import os
import asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import whisper
import yt_dlp

# "8472668826:AAH0yXeX2mHD7J8kfySB-zc7dJIpoLYa03k"
BOT_TOKEN = "8472668826:AAH0yXeX2mHD7J8kfySB-zc7dJIpoLYa03k"

# Определяем устройство: GPU (cuda) или CPU
import torch

# Определяем устройство: GPU или CPU
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Модель будет работать на: {device}")


# Загружаем модель (tiny для скорости, можно заменить на small/medium/large)
model = whisper.load_model("tiny", device=device)
print(f"Модель загружена! Работает на {device}")

# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет! Отправь ссылку на видео, и я сделаю из него текст.")

# Обработка сообщений (ссылок на видео)
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    await update.message.reply_text("Получил ссылку, начинаю обработку видео... ⏳")

    # Файл для скачивания видео
    video_filename = "video.mp4"
    ydl_opts = {
        "format": "best",
        "outtmpl": video_filename,
        "quiet": True,
    }

    try:
        # Скачиваем видео
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([text])
    except Exception as e:
        await update.message.reply_text(f"Ошибка при скачивании видео: {e}")
        return

    try:
        # Распознаём аудио в текст
        result = model.transcribe(video_filename)
        transcript = result["text"]

        # Если текст очень длинный, делим на файлы
        if len(transcript) > 4000:  # лимит Telegram
            filename = "transcript.txt"
            with open(filename, "w", encoding="utf-8") as f:
                f.write(transcript)
            await update.message.reply_document(document=open(filename, "rb"))
            os.remove(filename)
        else:
            await update.message.reply_text(transcript)
    except Exception as e:
        await update.message.reply_text(f"Ошибка при обработке видео: {e}")

    # Удаляем скачанное видео
    if os.path.exists(video_filename):
        os.remove(video_filename)

if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))

    print("🤖 Бот запущен")
    app.run_polling()


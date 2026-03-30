import os
import logging
import requests
from telegram import Update, WebAppInfo, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
WEBAPP_URL = os.environ.get("WEBAPP_URL", "https://your-domain.com")
YANDEX_DISK_PUBLIC_KEY = "https://disk.yandex.ru/d/7Gih9fvlR33XEg"

def get_yandex_files():
    """Fetch file list from Yandex Disk public folder"""
    api_url = "https://cloud-api.yandex.net/v1/disk/public/resources"
    params = {
        "public_key": YANDEX_DISK_PUBLIC_KEY,
        "limit": 100,
        "fields": "_embedded.items.name,_embedded.items.size,_embedded.items.type,_embedded.items.file,_embedded.items.mime_type,_embedded.items.path"
    }
    try:
        response = requests.get(api_url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        items = data.get("_embedded", {}).get("items", [])
        files = [item for item in items if item.get("type") == "file"]
        return files
    except Exception as e:
        logger.error(f"Error fetching Yandex Disk files: {e}")
        return []

def get_download_link(path: str):
    """Get direct download link for a file"""
    api_url = "https://cloud-api.yandex.net/v1/disk/public/resources/download"
    params = {
        "public_key": YANDEX_DISK_PUBLIC_KEY,
        "path": path
    }
    try:
        response = requests.get(api_url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        return data.get("href")
    except Exception as e:
        logger.error(f"Error getting download link: {e}")
        return None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send welcome message with Mini App button"""
    keyboard = [[
        InlineKeyboardButton(
            "📁 Открыть файлы",
            web_app=WebAppInfo(url=WEBAPP_URL)
        )
    ]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "👋 Привет! Я бот для доступа к AI-изображениям.\n\n"
        "Нажмите кнопку ниже, чтобы просмотреть и скачать файлы с Яндекс.Диска:",
        reply_markup=reply_markup
    )

async def files_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show file list with download links"""
    await update.message.reply_text("🔍 Загружаю список файлов...")
    
    files = get_yandex_files()
    
    if not files:
        await update.message.reply_text("❌ Не удалось загрузить файлы. Попробуйте позже.")
        return
    
    keyboard = []
    for file in files[:20]:  # limit to 20 files
        name = file.get("name", "Unknown")
        path = file.get("path", "")
        size = file.get("size", 0)
        size_str = f"{size // 1024}KB" if size < 1024*1024 else f"{size // (1024*1024)}MB"
        keyboard.append([
            InlineKeyboardButton(f"📄 {name} ({size_str})", callback_data=f"dl:{path}")
        ])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        f"📂 Найдено файлов: {len(files)}\nВыберите файл для скачивания:",
        reply_markup=reply_markup
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle download button clicks"""
    query = update.callback_query
    await query.answer()
    
    if query.data.startswith("dl:"):
        path = query.data[3:]
        await query.edit_message_text("⏳ Получаю ссылку для скачивания...")
        
        download_url = get_download_link(path)
        
        if download_url:
            filename = path.split("/")[-1]
            keyboard = [[InlineKeyboardButton("⬇️ Скачать файл", url=download_url)]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(
                f"✅ Файл: *{filename}*\nСсылка действительна 30 минут:",
                reply_markup=reply_markup,
                parse_mode="Markdown"
            )
        else:
            await query.edit_message_text("❌ Не удалось получить ссылку. Попробуйте позже.")

async def api_files(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Return JSON file list for WebApp"""
    files = get_yandex_files()
    import json
    await update.message.reply_text(json.dumps(files, ensure_ascii=False, indent=2))

def main():
    from telegram.ext import CallbackQueryHandler
    
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("files", files_command))
    app.add_handler(CommandHandler("api_files", api_files))
    app.add_handler(CallbackQueryHandler(button_handler))
    
    logger.info("Bot started...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()

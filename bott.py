import os
import requests
import yt_dlp
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackQueryHandler, ContextTypes

TOKEN = "7806258878:AAHJrHA7-86PF_S3NR4Oy9us391GuqQfrjA"
START_MESSAGE = """
🚀 <b>مرحباً بك في بوت التحميل!</b>

📥 يمكنك إرسال رابط من أي من هذه المنصات:
- Instagram
- TikTok
- YouTube
- Audiomack

⚠️ <i>كل شيء تنزله على مسؤوليتك وذنوب الأغاني بريئ منها البوت (مصمم لتنزيل الأشياء الحلال فقط)</i>
"""

# Dictionary to store user choices for YouTube links
user_choices = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(START_MESSAGE, parse_mode='HTML')

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    
    if "instagram.com" in text:
        await download_instagram(update, context)
    elif "tiktok.com" in text:
        await download_tiktok(update, context)
    elif "youtube.com" in text or "youtu.be" in text:
        await ask_youtube_choice(update, context)
    elif "audiomack.com" in text:
        await download_audiomack(update, context)
    else:
        await update.message.reply_text("⚠️ الرابط غير مدعوم أو غير صحيح. الرجاء إرسال رابط من إحدى المنصات المدعومة.")

async def ask_youtube_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    url = update.message.text
    
    keyboard = [
        [InlineKeyboardButton("🎬 فيديو كامل", callback_data=f"yt_video_{chat_id}")],
        [InlineKeyboardButton("🎵 ملف صوتي فقط", callback_data=f"yt_audio_{chat_id}")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    user_choices[chat_id] = url  # Store the URL with chat_id as key
    
    await update.message.reply_text(
        "🔍 كيف تريد تحميل هذا الفيديو من YouTube?",
        reply_markup=reply_markup
    )

async def youtube_choice_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    chat_id = int(data.split('_')[-1])
    
    if chat_id in user_choices:
        url = user_choices[chat_id]
        
        if data.startswith('yt_video'):
            await query.edit_message_text("⏳ جاري تحميل الفيديو من YouTube...")
            await download_youtube_video(update, context, url, chat_id)
        elif data.startswith('yt_audio'):
            await query.edit_message_text("⏳ جاري تحميل الصوت من YouTube...")
            await download_youtube_audio(update, context, url, chat_id)
        
        del user_choices[chat_id]  # Clean up
    else:
        await query.edit_message_text("⚠️ انتهت صلاحية الطلب. الرجاء إرسال الرابط مرة أخرى.")

async def download_instagram(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    chat_id = update.message.chat_id
    
    try:
        await update.message.reply_text("⏳ جاري تحميل الفيديو من Instagram...")
        
        # Using yt-dlp for Instagram download
        ydl_opts = {
            'format': 'best',
            'outtmpl': f'{chat_id}_insta.mp4',
            'quiet': True
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
        
        await context.bot.send_video(
            chat_id=chat_id,
            video=open(filename, 'rb'),
            caption="✅ تم التحميل من Instagram"
        )
        
        os.remove(filename)
    except Exception as e:
        await update.message.reply_text(f"❌ فشل التحميل: {str(e)}")

async def download_tiktok(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    chat_id = update.message.chat_id
    
    try:
        await update.message.reply_text("⏳ جاري تحميل الفيديو من TikTok...")
        
        # Using yt-dlp for TikTok download
        ydl_opts = {
            'format': 'best',
            'outtmpl': f'{chat_id}_tiktok.mp4',
            'quiet': True
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
        
        await context.bot.send_video(
            chat_id=chat_id,
            video=open(filename, 'rb'),
            caption="✅ تم التحميل من TikTok"
        )
        
        os.remove(filename)
    except Exception as e:
        await update.message.reply_text(f"❌ فشل التحميل: {str(e)}")

async def download_youtube_video(update: Update, context: ContextTypes.DEFAULT_TYPE, url, chat_id):
    try:
        # Using yt-dlp for YouTube video download
        ydl_opts = {
            'format': 'best',
            'outtmpl': f'{chat_id}_youtube.mp4',
            'quiet': True
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
        
        await context.bot.send_video(
            chat_id=chat_id,
            video=open(filename, 'rb'),
            caption="✅ تم تحميل الفيديو من YouTube"
        )
        
        os.remove(filename)
    except Exception as e:
        await context.bot.send_message(chat_id, f"❌ فشل تحميل الفيديو: {str(e)}")

async def download_youtube_audio(update: Update, context: ContextTypes.DEFAULT_TYPE, url, chat_id):
    try:
        # Using yt-dlp for YouTube audio download
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': f'{chat_id}_youtube.mp3',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'quiet': True
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info).replace('.webm', '.mp3').replace('.m4a', '.mp3')
        
        await context.bot.send_audio(
            chat_id=chat_id,
            audio=open(filename, 'rb'),
            caption="✅ تم تحميل الصوت من YouTube"
        )
        
        os.remove(filename)
    except Exception as e:
        await context.bot.send_message(chat_id, f"❌ فشل تحميل الصوت: {str(e)}")

async def download_audiomack(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    chat_id = update.message.chat_id
    
    try:
        await update.message.reply_text("⏳ جاري تحميل الملف من Audiomack...")
        
        # Using yt-dlp for Audiomack download
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': f'{chat_id}_audiomack.mp3',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'quiet': True
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info).replace('.m4a', '.mp3')
        
        await context.bot.send_audio(
            chat_id=chat_id,
            audio=open(filename, 'rb'),
            caption="✅ تم التحميل من Audiomack"
        )
        
        os.remove(filename)
    except Exception as e:
        await update.message.reply_text(f"❌ فشل التحميل: {str(e)}")

def main():
    application = Application.builder().token(TOKEN).build()
    
    # Handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.add_handler(CallbackQueryHandler(youtube_choice_handler))
    
    # Start the bot
    application.run_polling()

if __name__ == "__main__":
    main()
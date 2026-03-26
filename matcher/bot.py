import os
import logging
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
    ConversationHandler,
)
from .utils import (
    extract_text_from_pdf,
    extract_text_from_docx,
    calculate_ats_score,
    get_ai_advice,
    optimize_resume_content,
    generate_resume_pdf,
)
from django.conf import settings

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Conversation states
CHOOSING_ACTION, WAITING_FOR_JD, WAITING_FOR_RESUME = range(3)

async def log_all_updates(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.info(f"RECEIVED UPDATE: {update}")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    logger.info(f"Received /start from user {update.effective_user.id}")
    reply_keyboard = [["Analyze Resume"], ["Optimize Resume"], ["Help"]]
    await update.message.reply_text(
        "Hi! I'm your Resume Matcher Bot. \U0001F916\n\n"
        "I can help you check your ATS score or **Optimize your Resume** with AI.\n"
        "Choose an option below:",
        reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True),
    )
    return CHOOSING_ACTION

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "To use this bot:\n"
        "1. Click **'Analyze Resume'** or **'Optimize Resume'**.\n"
        "2. Paste the **Job Description** when prompted.\n"
        "3. Upload your **Resume (PDF or DOCX)**.\n"
        "4. Get your results instantly!"
    )

async def handle_choice(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text
    if text in ["Analyze Resume", "Optimize Resume"]:
        context.user_data["action"] = text
        await update.message.reply_text(
            f"Great! You chose **{text}**.\n\nNow, please paste the **Job Description** text here:",
            reply_markup=ReplyKeyboardRemove(),
        )
        return WAITING_FOR_JD
    else:
        await help_command(update, context)
        return CHOOSING_ACTION

async def received_jd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["job_description"] = update.message.text
    await update.message.reply_text(
        "Job Description received. Now, please upload your **Resume (PDF or DOCX file)**:"
    )
    return WAITING_FOR_RESUME

async def received_resume(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    document = update.message.document
    if not document:
        await update.message.reply_text("Please upload a file (PDF or DOCX).")
        return WAITING_FOR_RESUME

    file_name = document.file_name
    if not (file_name.endswith('.pdf') or file_name.endswith('.docx')):
        await update.message.reply_text("Unsupported format. Please upload a PDF or DOCX file.")
        return WAITING_FOR_RESUME

    await update.message.reply_text("Analyzing your resume... This might take a few seconds. \u23F3")
    
    new_file = await context.bot.get_file(document.file_id)
    file_ext = os.path.splitext(file_name)[1]
    temp_path = os.path.join(settings.MEDIA_ROOT, f"temp_bot_{update.effective_user.id}{file_ext}")
    
    os.makedirs(os.path.dirname(temp_path), exist_ok=True)
    await new_file.download_to_drive(temp_path)

    try:
        if file_ext == '.pdf':
            resume_text = extract_text_from_pdf(temp_path)
        else:
            resume_text = extract_text_from_docx(temp_path)
        
        jd_text = context.user_data.get("job_description", "")
        
        if context.user_data.get("action") == "Analyze Resume":
            # Calculate Score
            score, missing_keywords = calculate_ats_score(resume_text, jd_text)
            
            # Get AI Advice
            ai_advice = get_ai_advice(resume_text, jd_text)
            
            # Formatting report
            report = (
                f"\U0001F4CA **ATS Match Score: {score}%**\n\n"
                f"\U0001F50D **Top Missing Keywords:**\n" + ", ".join(missing_keywords) + "\n\n"
                f"\U0001F4A1 **AI Advice:**\n{ai_advice[:3000]}"
            )
            await update.message.reply_text(report, parse_mode='Markdown')
        else:
            # Optimize Resume
            await update.message.reply_text("Rewriting your resume to match the JD... This may take up to a minute. \u2699\ufe0f")
            optimized_text = optimize_resume_content(resume_text, jd_text)
            
            # Generate PDF
            pdf_path = os.path.join(settings.MEDIA_ROOT, f"optimized_resume_{update.effective_user.id}.pdf")
            if generate_resume_pdf(optimized_text, pdf_path):
                await update.message.reply_text("\u2728 **Your resume has been optimized!** Here is the PDF version:")
                with open(pdf_path, 'rb') as pdf_file:
                    await context.bot.send_document(
                        chat_id=update.effective_chat.id,
                        document=pdf_file,
                        filename="Optimized_Resume.pdf"
                    )
                # Cleanup PDF
                if os.path.exists(pdf_path):
                    os.remove(pdf_path)
            else:
                await update.message.reply_text("✨ **Optimized Resume Content (Text Version):**")
                await update.message.reply_text(optimized_text[:4000])
        
    except Exception as e:
        logger.error(f"Error processing resume: {e}")
        await update.message.reply_text("Sorry, there was an error processing your resume.")
    
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("Process cancelled. Type /start to try again.", reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END

def run_bot():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        print("TELEGRAM_BOT_TOKEN not found in environment variables.")
        return

    application = ApplicationBuilder().token(token).build()

    application.add_handler(ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            CHOOSING_ACTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_choice)],
            WAITING_FOR_JD: [MessageHandler(filters.TEXT & ~filters.COMMAND, received_jd)],
            WAITING_FOR_RESUME: [MessageHandler(filters.Document.ALL, received_resume)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    ))
    
    # Add a catch-all logger
    application.add_handler(MessageHandler(filters.ALL, log_all_updates), group=-1)
    
    application.add_handler(CommandHandler("help", help_command))

    print("Telegram Bot is running...")
    application.run_polling()

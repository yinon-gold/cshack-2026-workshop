from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters
from telegram.ext import ContextTypes
from telegram import Update
from pathlib import Path
import logging
import time
import os
from llm import LanguageModel, TranscriberModel

from dotenv import load_dotenv
load_dotenv()

OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')
OPENROUTER_API_BASE = os.getenv('OPENROUTER_API_BASE')

# Set up logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


llm = LanguageModel(
    model_name="deepseek/deepseek-v4-flash",
    temperature=0.0,
)

transcriber = TranscriberModel(model_name="openai/whisper-large-v3")

app = ApplicationBuilder().token(os.getenv('TELEGRAM_BOT_TOKEN')).build()


def set_handlers(app):
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("history", history_command))
    
    # We can add a default command handler for all messages that are not commands
    # app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo)) # not used for now

    # Part 2 - Add a command handler for the /ask command
    app.add_handler(CommandHandler("ask", ask_command))

    app.add_handler(MessageHandler(filters.VOICE, voice_command))


async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Send the user message back
    """
    await update.message.reply_text(update.message.text)
    # context.chat_data.append(update.message.text)


async def start_command(update: Update, context):
    """
    What to do when the command /start is sent - just a sample text
    """
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="Hello! I'm your bot. How can I assist you today? Chat history is cleared.",
    )
    context.chat_data.clear()


async def history_command(update: Update, context):
    """
    What to do when the command /history is sent - show the chat history
    """
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="Chat history:\n" + "\n".join([f"{timestamp}: {transcription}" for timestamp, transcription in sorted(context.chat_data.items())]),
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    What to do when the command /help is sent - show available commands
    """
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        reply_to_message_id=update.message.message_id, # means reply to the message
        text="""
Here are the commands you can use:
/start - Start the bot
/help - Get help
/ask - Ask the LLM about the conversation
/history - Show the chat history
Send a voice message to activate `voice_command`
             """.strip()

    )

    # logger.info(f"Chat data: {context.chat_data}")
    try:
        logger.info(f"Chat data: {app.get_chat_data()}")
    except Exception as e:
        logger.error(f"Failed to get chat data: {str(e)}")


async def ask_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    What to do when the command /ask is sent - ask the LLM about the current conversation
    """
      
    conversation_history = context.chat_data

    if not conversation_history:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text="No conversation history found. Not doing anything."
        )
        return

    text_content = "\n".join([f"{timestamp}: {transcription}" for 
        timestamp, transcription in sorted(conversation_history.items())])
    
    instruction = " ".join(context.args) if context.args else None
    if not instruction:
        instruction = "Please summarize the following conversation in a short paragraph."
      
    # Call the LLM with the user input
    prompt = f"""
You are a helpful assistant that follows instructions for medical first responders that some messages from a bystander.

{instruction}

Conversation history:
{text_content}
    """.strip()

    response = llm(prompt)

    # Send the response back to the user
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=response,
    )

async def voice_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    What to do when the voice message is sent - transcribe it and add to the conversation
    """
    logger.info(f"Voice command received")

    # Get the voice message from the update
    voice_message = update.message.voice
    tg_file = await context.bot.get_file(voice_message.file_id)
    
    timestamp = time.strftime("%Y%m%d-%H%M%S", time.localtime())
    # Download the voice message
    out_path = Path(f"bot/voice_messages/{timestamp}_{voice_message.file_unique_id}.ogg")
    await tg_file.download_to_drive(out_path)
    
    # Transcribe the voice message
    transcription = transcriber(out_path)
    
    
    context.chat_data[timestamp] = transcription

    # Add the transcription to the conversation
    await context.bot.send_message(chat_id=update.effective_chat.id, text=transcription)


def main():
    # app = build_app()
    set_handlers(app)

    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()

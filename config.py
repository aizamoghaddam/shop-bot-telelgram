import telebot


BOT_TOKEN = '7928459088:AAGoBpNEK9YgWbTx2tgobil9WjDk7HrPEhY'
ADMIN_IDS = [5304632888, 8093238643]
bot = telebot.TeleBot(BOT_TOKEN)
# CHANNEL_IDS = [-1002424959219]
CHANNEL_IDS = {

}



def send_massage_safe(chat_id, text, **kwargs):
    try:
        bot.send_message(chat_id, text, **kwargs)
    except Exception as e:
        print(f"❌ خطا در ارسال پیام به {chat_id}: {e}")
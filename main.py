from Tools.i18n.msgfmt import MESSAGES

from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import *
import telebot
import time
from panel_admin import PanelAdmin





def main_menu():
    markup = InlineKeyboardMarkup()
    markup.row_width = 2
    markup.add(
        InlineKeyboardButton("🛒 مشاهده محصولات", callback_data="view_products"),
        InlineKeyboardButton("📦 سفارشات من", callback_data="my_orders"),
        InlineKeyboardButton("🎮 گیمیفیکیشن", callback_data="gamification"),
        InlineKeyboardButton("⚙ تنظیمات", callback_data="settings")
    )
    return markup

@bot.message_handler(commands=['start', 'start start'])
def send_welcome(message):
    bot.send_message(message.chat.id, "سلام! به فروشگاه ما خوش آمدید. از منوی زیر انتخاب کنید:",
                     reply_markup=main_menu())


@bot.message_handler(commands=['admin'])
def panel_admin(message):
    admin_panel = PanelAdmin(message)
    if message.chat.id in ADMIN_IDS :
        admin_panel.show_panel_admin()

    else:
        print('fouk you')




@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    admin_panel = PanelAdmin(call.message)
    send_menu_class = ViewProducts(call.message)
    if call.data == "view_products":
        send_menu_class.show_menu()
    elif call.data == "my_orders":
        bot.send_message(call.message.chat.id, "developing")
    elif call.data == "gamification":
        bot.send_message(call.message.chat.id, "developing")
    elif call.data == "settings":
        bot.send_message(call.message.chat.id, "developing")
    elif call.data == "List_of_bags":
        send_menu_class.bags_section()
    elif call.data == "List_of_shoes":
        send_menu_class.shoes_session()
    elif call.data == "List_of_clothes":
        send_menu_class.clothes_section()
    elif call.data == "Pants_list":
        send_menu_class.pants_session()
    elif call.data == "Underwear_list":
        send_menu_class.underwear_section()
    elif call.data == "Add_product":
        admin_panel.add_product()
    elif call.data == 'add_image_for_product_yes':
        admin_panel.get_image()
    elif call.data == 'add_image_for_product_no':
        admin_panel.save_product_without_image()




class ViewProducts:
    def __init__(self, message):
        self.message = message


    def show_menu(self):
        text = "سلام ب بخش محصولات خوش اومدید یکی از کتگوری های زیر رو انتخاب کنید 🤍"


        markup = InlineKeyboardMarkup()
        markup.row_width = 2
        markup.add(
      InlineKeyboardButton('کیف', callback_data='List_of_bags'),
            InlineKeyboardButton('کفش', callback_data='List_of_shoes'),
            InlineKeyboardButton('لباس', callback_data='List_of_clothes'),
            InlineKeyboardButton('شلوار', callback_data='Pants_list'),
            InlineKeyboardButton('لباس زیر', callback_data='Underwear_list'),
        )

        bot.send_message(self.message.chat.id, text, reply_markup=markup)


    def bags_section(self):
        text = 'شما ب بخش کیف ها هدایت شدید میتونید ب این صورت سرچ کنید'

        bot.send_message(self.message.chat.id, text)

    def shoes_session(self):
        text = 'شما ب بخش کفش ها هدایت شدید میتونید ب این صورت سرچ کنید'

        bot.send_message(self.message.chat.id, text)

    def clothes_section(self):
        text = 'شما ب بخش لباس ها هدایت شدید میتونید ب این صورت سرچ کنید'

        bot.send_message(self.message.chat.id, text)

    def pants_session(self):
        text = 'شما ب بخش شلوار ها هدایت شدید میتونید ب این صورت سرچ کنید'

        bot.send_message(self.message.chat.id, text)

    def underwear_section(self):
        text = 'شما ب بخش لباس زیر ها هدایت شدید میتونید ب این صورت سرچ کنید'

        bot.send_message(self.message.chat.id, text)



while True:
    try:
        bot.polling(none_stop=True, interval=1, timeout=20)
    except Exception as e:
        print(f"Polling Error: {e}")
        time.sleep(5)
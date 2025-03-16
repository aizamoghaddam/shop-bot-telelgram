from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, InlineQueryResultArticle, InputTextMessageContent

import database
from config import *
import time
from panel_admin import PanelAdmin
from search_in_products import Search



def is_member(user_id):
    if CHANNEL_IDS:
        for channel_name, channel_username in CHANNEL_IDS.items():
            try:
                member = bot.get_chat_member(f'@{channel_username}', user_id)
                if member.status in ["left", "kicked"]:
                    return False
            except Exception:
                return False
            return True
    else:
        return True


def send_join_keyboard(chat_id):
    markup = InlineKeyboardMarkup()
    for channel_name, channel_username in CHANNEL_IDS.items():
        btn = InlineKeyboardButton(f'عضویت در {channel_name}', url=f"https://t.me/{channel_username}")

        markup.add(btn)

    btn_check = InlineKeyboardButton("✅ بررسی عضویت", callback_data="check_membership")
    markup.add(btn_check)

    bot.send_message(chat_id, "🚀 برای استفاده از ربات، ابتدا در کانال‌های زیر عضو شوید:", reply_markup=markup)



def check_membership(call):
    print('ok')
    user_id = call.from_user.id
    if is_member(user_id):
        bot.edit_message_text("درود شما عضو تمام چنل ها شدید برای شروع مجدد دوباره ربات رو ارسال کنید", call.message.chat.id, call.message.message_id)
    else:
        send_join_keyboard(user_id)

def main_menu():
    markup = InlineKeyboardMarkup()
    markup.row_width = 2
    markup.add(
        InlineKeyboardButton('جست جو در فروشگاه 🛒', callback_data='search_in_product'),
        InlineKeyboardButton("🛒 مشاهده محصولات", callback_data="view_products"),
        # InlineKeyboardButton("📦 سفارشات من", callback_data="my_orders"),
        # InlineKeyboardButton("🎮 گیمیفیکیشن", callback_data="gamification"),
        # InlineKeyboardButton("⚙ تنظیمات", callback_data="settings")
    )
    return markup

@bot.message_handler(commands=['start', 'start start'])
def send_welcome(message):
    chat_id = message.chat.id
    if is_member(chat_id):
        admin_panel = PanelAdmin(message)

        conn = database.connect_online_shop_db()

        cur = conn.cursor()

        cur.execute("INSERT INTO users (chat_id) VALUES (%s) ON CONFLICT (chat_id) DO NOTHING;", (chat_id,))
        conn.commit()

        bot.send_message(message.chat.id, "سلام! به فروشگاه ما خوش آمدید. از منوی زیر انتخاب کنید:",
                         reply_markup=main_menu())

    else:
        send_join_keyboard(chat_id)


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
    search = Search(call.message)
    if call.data == "search_in_product":
        search.send_menu_search_in_all_products()
    elif call.data == "view_products":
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
    elif call.data == 'Add_to_cart':
        pass
    elif call.data == 'Direct_purchase':
        pass
    elif call.data == 'Show_number_users':
        admin_panel.show_number_user()
    elif call.data == 'Send_broadcast':
        admin_panel.get_broadcast()
    elif call.data == 'check_membership':
        check_membership(call)
    elif call.data == 'Set_Channel':
        admin_panel.get_button_name_for_set_channel()
    elif call.data == 'Remove_channel':
        admin_panel.get_info_for_remove_channel()
    elif call.data == 'Edit_product':
        pass
    elif call.data == 'Remove_product':
        pass
    elif call.data == 'Add_category':
        admin_panel.get_name_category()
    elif call.data.startswith('category_'):
        search.search_with_category(call.data)
    elif call.data == 'add_category_for_product_yes':
        admin_panel.get_category()
    elif call.data == 'no_category':
        admin_panel.image_product_menu(call.data)






class ViewProducts:
    def __init__(self, message):
        self.message = message


    def show_menu(self):
        text = "سلام ب بخش محصولات خوش اومدید یکی از کتگوری های زیر رو انتخاب کنید 🤍"


        conn = database.connect_online_shop_db()
        cur = conn.cursor()

        cur.execute('SELECT category FROM categorys')
        records = cur.fetchall()

        markup = InlineKeyboardMarkup()
        markup.row_width = 2


        buttons = []
        for record in records:
            buttons.append(InlineKeyboardButton(text=record[0], callback_data=f'category_{record[0]}'))


        markup.add(*buttons)
        bot.send_message(self.message.chat.id, text, reply_markup=markup)


    # def bags_section(self):
    #     text = 'شما ب بخش کیف ها هدایت شدید میتونید ب این صورت سرچ کنید'
    #
    #     bot.send_message(self.message.chat.id, text)
    #
    # def shoes_session(self):
    #     text = 'شما ب بخش کفش ها هدایت شدید میتونید ب این صورت سرچ کنید'
    #
    #     bot.send_message(self.message.chat.id, text)
    #
    # def clothes_section(self):
    #     text = 'شما ب بخش لباس ها هدایت شدید میتونید ب این صورت سرچ کنید'
    #
    #     bot.send_message(self.message.chat.id, text)
    #
    # def pants_session(self):
    #     text = 'شما ب بخش شلوار ها هدایت شدید میتونید ب این صورت سرچ کنید'
    #
    #     bot.send_message(self.message.chat.id, text)
    #
    # def underwear_section(self):
    #     text = 'شما ب بخش لباس زیر ها هدایت شدید میتونید ب این صورت سرچ کنید'
    #
    #     bot.send_message(self.message.chat.id, text)
    #


while True:
    try:
        bot.polling(none_stop=True, interval=1, timeout=20)
    except Exception as e:
        print(f"Polling Error: {e}")
        time.sleep(5)
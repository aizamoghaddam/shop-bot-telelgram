"""
ماژول مین ک اصلی ترین بخش های ربات در این ماژول قرار دارند و با بقیه ماژول ها در این ماژول اکانکشن
برقرار میشود کل کالبک دیتا ها در همین ماژول مدیریت میشود
داک استرینگ هر فانکشن رو روش قرار میدم
"""
from config import *
from panel_admin import PanelAdmin
from search_in_products import Search
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from user_pannel import UserPanel
from gamification import Gamification
import database
import time

# ======================> بخش مدیریت جوین اجباری

def is_member(user_id):
    """
    این فانکشن وظیفه بررسی جویین بودن در چنل هارا دارد و true , false بر میگرداند
    """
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
    """
    این فانکشن وظیفه ارسال کیبورد جویین اجباری را داری
    """
    try:
        markup = InlineKeyboardMarkup()
        for channel_name, channel_username in CHANNEL_IDS.items():
            btn = InlineKeyboardButton(f'عضویت در {channel_name}', url=f"https://t.me/{channel_username}")

            markup.add(btn)

        btn_check = InlineKeyboardButton("✅ بررسی عضویت", callback_data="check_membership")
        markup.add(btn_check)

        bot.send_message(chat_id, "🚀 برای استفاده از ربات، ابتدا در کانال‌های زیر عضو شوید:", reply_markup=markup)
    except Exception as e:
        send_massage_safe(chat_id, f'خطا در {e}')




def check_membership(call):
    """
    این فانکشن از دو فانکشن ایز ممبر و سند جویین کیبورد استفاده میکند یجورایی فانکشن مادر هست
    """
    try:
        user_id = call.from_user.id
        if is_member(user_id):
            bot.edit_message_text("درود شما عضو تمام چنل ها شدید برای شروع مجدد دوباره ربات رو ارسال کنید", call.message.chat.id, call.message.message_id)
        else:
            send_join_keyboard(user_id)

    except Exception as e:
        send_massage_safe(call.message.chat.id, f'خطا در {e}')


# ======================>



def main_menu():
    """
    این فانکشن برای ساخت کیبورد منو اصلی است
    :return:
    """
    markup = InlineKeyboardMarkup()
    markup.row_width = 2
    markup.add(
        InlineKeyboardButton('جست جو در فروشگاه 🛒', callback_data='search_in_product'),
        InlineKeyboardButton("🛒 مشاهده محصولات", callback_data="view_products"),
        InlineKeyboardButton("📦 سبد خرید من", callback_data="my_orders"),
        InlineKeyboardButton("🎮 گیمیفیکیشن", callback_data="gamification"),
        InlineKeyboardButton("⚙ تنظیمات / ثبت اطلاعات", callback_data="settings"),
    )
    return markup

@bot.message_handler(commands=['start', 'start start'])
def send_welcome(message):
    """
    این فانکشن برای ارسال منو اصلی هست و یوزر رو در دیتا بیس زخیره میکند همچنین جویین اجباری را چک میکند
    """
    try:
        chat_id = message.chat.id
        if is_member(chat_id):
            chat_id2 = str(message.chat.id)
            args = message.text.split()


            admin_panel = PanelAdmin(message)

            conn = database.connect_online_shop_db()

            cur = conn.cursor()

            cur.execute("INSERT INTO users (chat_id) VALUES (%s) ON CONFLICT (chat_id) DO NOTHING;", (chat_id,))
            conn.commit()
            conn.close()
            cur.close()


            bot.send_message(message.chat.id, "سلام! به فروشگاه ما خوش آمدید. از منوی زیر انتخاب کنید:",
                             reply_markup=main_menu())

            handle_referral(chat_id, args)

        else:
            send_join_keyboard(chat_id)

    except Exception as e:
        send_massage_safe(message.chat.id, f'خطا در {e}')


@bot.message_handler(commands=['admin'])
def panel_admin(message):
    """
    این فانکشن وظیفه برسی اینکه یوزر جزو ادمین ها هست یا نه و نمایش پنل ادمین را دارد
    :param message:
    :return: منو پنل ادمین
    """
    try:
        admin_panel = PanelAdmin(message)
        if message.chat.id in ADMIN_IDS :
            admin_panel.show_panel_admin()

        else:
            bot.send_message(message.chat.id, 'شما دسترسی ب این بخش ندارید')
    except Exception as e:
        send_massage_safe(message.chat.id, f'خطا در {e}')





@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    """
    تمام کال بک دیتا ها در این فانکشن وارد میشوند
    """
    try:
        admin_panel = PanelAdmin(call.message)
        send_menu_class = ViewProducts(call.message)
        search = Search(call.message)
        user_panel = UserPanel(call.message)
        gamification = Gamification(call.message.chat.id)
        if call.data == "search_in_product":
            search.send_menu_search_in_all_products()
        elif call.data == "view_products":
            send_menu_class.show_menu()
        elif call.data == "my_orders":
            user_panel.show_product_in_cart()
        elif call.data == "gamification":
            gamification.show_menu()
        elif call.data == "settings":
            user_panel.send_menu_user_data()
        elif call.data == "Add_product":
            admin_panel.add_product()
        elif call.data == 'add_image_for_product_yes':
            admin_panel.get_image()
        elif call.data == 'add_image_for_product_no':
            admin_panel.save_product_without_image()
        elif call.data.startswith('Add_to_cart'):
            user_panel.add_to_cart(call.data)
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
        elif call.data == 'Remove_product':
            admin_panel.get_id_for_remove_products()
        elif call.data == 'Add_category':
            admin_panel.get_name_for_add_category_to_database()
        elif call.data.startswith('category_'):
            search.search_with_category(call.data)
        elif call.data == 'add_category_for_product_yes':
            admin_panel.get_category()
        elif call.data == 'no_category':
            admin_panel.image_product_menu(call.data)
        elif call.data == 'Remove_category':
            admin_panel.get_category_name_for_delete()
        elif call.data.startswith('show_product_with_id_in_cart'):
            user_panel.show_product_with_id(call.data)
        elif call.data.startswith('remove_from_cart'):
            user_panel.remove_from_cart(call.data)
        elif call.data.startswith('Complete_the_purchase'):
            user_panel.complete_the_purchase(data=call.data)
            # user_panel.show_menu_gift_code(call.data)
        elif call.data == 'get_gift_code':
            user_panel.get_gift_code()
        elif call.data == 'dont_have_gift_code':
            user_panel.dont_have_gift_code()
        elif call.data == 'in_setting_add_name':
            user_panel.get_name_in_user_panel()
        elif call.data == 'in_setting_add_address':
            user_panel.get_address_in_user_panel()
        elif call.data == 'in_setting_add_email':
            user_panel.get_email_in_user_panel()
        elif call.data == 'in_setting_add_phone':
            user_panel.get_phone_number_in_user_panel()
        elif call.data == "gamification":
            gamification.show_menu()
        elif call.data == "spin_wheel":
            gamification.spin_wheel()
        elif call.data == "view_points":
            gamification.view_points(call)
        elif call.data == "join_challenges":
            gamification.request_instagram_screenshot()
        elif call.data.startswith('Reply_to_the_customer_in_the_purchase_completion_panel'):
            admin_panel.Reply_to_the_customer_in_the_purchase_completion_panel(call)
        elif call.data == 'create_gift_code_for_admin':
            admin_panel.create_gift_code_for_admin()
        elif call.data == 'remove_gift_code':
            admin_panel.get_code_for_remove_gift_code()

    except Exception as e:
        send_massage_safe(call.message.chat.id, f'خطا در {e}')







class ViewProducts:
    """
    کلاس نمایش کتگوری ها و کتگوری های موجود را ب ی منو اینلاین تبدیل میکند و برای یوزر ارسال میکند
    """
    try:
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

    except Exception as e:
        print(f'خطا {e}')



# =====================

from gamification import add_to_field_gifts
import string
import random

def handle_referral(chat_id: str, args: list):
    conn = database.connect_online_shop_db()  # اتصال به دیتابیس
    cursor = conn.cursor()

    # چک می‌کنیم که آیا این کاربر قبلاً ثبت شده یا نه
    cursor.execute("SELECT * FROM users WHERE chat_id = %s;", (str(chat_id),))
    user_exists = cursor.fetchone()

    if user_exists:  # اگر کاربر قبلاً ثبت شده
        if len(args) > 1:  # اگر لینک رفرال ارسال شده
            referrer_id = args[1]

            if referrer_id != chat_id:  # چک می‌کنیم که کاربر خودش خودش رو دعوت نکرده باشه
                # چک می‌کنیم که آیا این دعوت‌کننده قبلاً از این لینک کسی رو دعوت کرده یا نه
                cursor.execute("SELECT * FROM users WHERE referrer_id = %s;", (str(referrer_id),))
                referred_users = cursor.fetchall()

                if not referred_users:  # اگر هیچ کاربری با این لینک دعوت نشده باشد
                    # ایجاد کد تخفیف تصادفی برای گیفت
                    chars = string.ascii_letters + string.digits  # می‌تونید حروف و اعداد رو برای کد استفاده کنید
                    var1 = "1" + ''.join(random.choices(chars, k=4))  # کد تصادفی 4 کاراکتری
                    prize = f"کد تخفیف 10% = {var1}"  # پرایز

                    # استفاده از فانکشن add_to_field_gifts برای اضافه کردن گیفت به فیلد gifts
                    add_to_field_gifts(referrer_id, prize)

                    # آپدیت کردن referrer_id برای کاربر
                    cursor.execute("""
                        UPDATE users
                        SET referrer_id = %s
                        WHERE chat_id = %s;
                    """, (referrer_id, str(chat_id)))

                    print(f"✅ اطلاعات کاربر {chat_id} با لینک رفرال {referrer_id} آپدیت شد و گیفت به معرف داده شد.")
                else:
                    print("🚫 این دعوت‌کننده قبلاً از این لینک افراد دیگری رو دعوت کرده است.")
            else:
                # خودت خودتو دعوت کردی؟ هیچ آپدیتی نمی‌کنیم
                print("🚫 شما نمی‌توانید خودتان را دعوت کنید.")
        else:
            # اگر لینک رفرال ارسال نشده، فقط اطلاعات خود کاربر رو آپدیت می‌کنیم
            print("✅ اطلاعات کاربر بدون لینک رفرال آپدیت شد.")

        conn.commit()  # ذخیره تغییرات در دیتابیس
    else:
        print("🚫 این کاربر قبلاً ثبت نشده است.")  # اگر کاربر از قبل ثبت نشده بود

    conn.close()  # بستن اتصال به دیتابیس

while True:
    try:
        bot.polling(none_stop=True, interval=1, timeout=20)
    except Exception as e:
        print(f"Polling Error: {e}")
        time.sleep(5)
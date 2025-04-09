from config import bot, ADMIN_IDS
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import random
import database
import datetime
import string
from config import *

def can_use_spin_wheel(user_id):
    try:
        conn = database.connect_online_shop_db()
        cursor = conn.cursor()
        cursor.execute("SELECT last_used FROM users WHERE chat_id = %s", (str(user_id),))
        result = cursor.fetchone()
        now = datetime.datetime.now().date()

        if result and result[0]:
            last_used = result[0]
            if last_used.isocalendar()[1] == now.isocalendar()[1] and last_used.year == now.year:
                return False

            cursor.execute("UPDATE users SET last_used = %s WHERE chat_id = %s", (now, str(user_id)))
        else:
            cursor.execute("UPDATE users SET last_used = %s WHERE chat_id = %s", (now, str(user_id)))

        conn.commit()
        conn.close()
        cursor.close()
        return True

    except Exception as e:
        send_massage_safe(user_id, f'خطا در {e}')



def add_to_field_gifts(chat_id, gift):
    try:
        conn = database.connect_online_shop_db()
        cursor = conn.cursor()
        cursor.execute("""
                UPDATE users 
                SET gifts = gifts || %s 
                WHERE chat_id = %s
            """, ([gift], str(chat_id)))
        conn.commit()
        conn.close()
        cursor.close()
    except Exception as e:
        send_massage_safe(chat_id, f'خطا در {e}')



class Gamification:
    def __init__(self, user_id):
        self.user_id = user_id

    def show_menu(self):
        try:
            markup = InlineKeyboardMarkup()
            markup.add(
                InlineKeyboardButton("🎡 چرخ شانس", callback_data="spin_wheel"),
                InlineKeyboardButton("🏆 مشاهده امتیازات", callback_data="view_points"),
                InlineKeyboardButton("📸 ارسال اسکرین‌شات اینستاگرام", callback_data="send_instagram"),
                InlineKeyboardButton("👥 معرفی دوستان و دریافت جایزه", callback_data="refer_friend")
            )
            bot.send_message(self.user_id, "🎮 به بخش گیمیفیکیشن خوش آمدید! یکی از گزینه‌های زیر را انتخاب کنید:",
                             reply_markup=markup)
        except Exception as e:
            send_massage_safe(self.user_id, f'خطا در {e}')


    @staticmethod
    def spin_wheel(call):
        try:
            if can_use_spin_wheel(call.message.chat.id):
                chars = string.ascii_letters + string.digits
                var1 = "1" + ''.join(random.choices(chars, k=4))
                var2 = "2" + ''.join(random.choices(chars, k=4))
                prizes = [f"کد تخفیف 10% = {var1} ", f"کد تخفیف 20% = {var2} ", "ارسال رایگان",]
                reward = random.choice(prizes)
                print(reward)
                bot.send_message(call.message.chat.id, f"🎡 نتیجه چرخش: {reward}")
                add_to_field_gifts(call.message.chat.id, reward)
            else:
                bot.send_message(call.message.chat.id, 'در هفته بیشتر از یکبار نمیتوانید از این بخش استفاده کنید')
        except Exception as e:
            send_massage_safe(call.message.chat.id, f'خطا در {e}')

    @staticmethod
    def view_points(call):
        try:
            conn = database.connect_online_shop_db()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT gifts FROM users WHERE chat_id = %s
            """, (str(call.message.chat.id),))

            result = cursor.fetchone()

            if result:
                gift = result[0]
                message = f"جوایز شما : \n\n {gift}"
            else:
                message = "هیچ جایزه ای برای شما موجود نیست."


            bot.send_message(call.message.chat.id, message)

            # بستن ارتباط با دیتابیس
            conn.commit()
            conn.close()
            cursor.close()

        except Exception as e:
            send_massage_safe(call.message.chat.id, f'خطا در {e}')

    @staticmethod
    def request_instagram_screenshot(call):
        try:
            bot.send_message(call.message.chat.id,
                             "📸 لطفاً از استوری یا پستی که آیدی اینستاگرام ما را تگ کردید، اسکرین‌شات بگیرید و همین‌جا ارسال کنید.")
            bot.register_next_step_handler(call.message, check_instagram_tag)
        except Exception as e:
            send_massage_safe(call.message.chat.id, f'خطا در {e}')

    @staticmethod
    def check_instagram_tag(message):
        try:
            user_id = message.chat.id
            photo_id = message.photo[-1].file_id

            for admin in ADMIN_IDS:
                bot.send_photo(admin, photo_id, caption=f"📸 درخواست بررسی تگ اینستاگرام از کاربر {user_id}\n"
                                                        "❓ تایید می‌کنید؟",
                               reply_markup=InlineKeyboardMarkup().add(
                                   InlineKeyboardButton("✅ تایید", callback_data=f"confirm_instagram_{user_id}"),
                                   InlineKeyboardButton("❌ رد", callback_data=f"reject_instagram_{user_id}")
                               ))
            bot.send_message(user_id, "✅ اسکرین‌شات شما برای تایید ارسال شد. پس از بررسی، کد تخفیف دریافت خواهید کرد!")
        except Exception as e:
            send_massage_safe(message.chat.id, f'خطا در {e}')

    @staticmethod
    def handle_instagram_confirmation(call):
        try:
            user_id = str(call.data.split("_")[2])

            if call.data.startswith("confirm_instagram_"):
                chars = string.ascii_letters + string.digits
                var1 = "1" + ''.join(random.choices(chars, k=4))
                prizes = f"کد تخفیف 10% = {var1}"
                add_to_field_gifts(user_id, prizes)

                # discount_code = f"INSTAGIFT-{random.randint(1000, 9999)}"
                bot.send_message(user_id, 'تبریک تگ ایستاگرام شما از سمت ادمین تایید شد و ی کد تخفیف 10 درصد ب پنل جوایز شما اضاف شد!✅')
                bot.send_message(call.message.chat.id, "✅ کد تخفیف برای کاربر ارسال شد.")
            elif call.data.startswith("reject_instagram_"):
                bot.send_message(user_id, "❌ متاسفانه تگ شما تایید نشد. لطفاً دوباره امتحان کنید.")
                bot.send_message(call.message.chat.id, "⛔ درخواست رد شد.")
        except Exception as e:
            send_massage_safe(call.message.chat.id, f'خطا در {e}')

    @staticmethod
    def refer_friend(call):
        try:
            user_id = call.message.chat.id
            referral_link = f"https://t.me/shoptest021_bot?start={user_id}"
            bot.send_message(user_id, f"👥 لینک دعوت شما:\n\n{referral_link}\n\n"
                                      "هر دوست شما که با این لینک عضو شود، یک کد تخفیف ۱۰٪ دریافت می‌کنید!")
        except Exception as e:
            send_massage_safe(call.message.chat.id, f'خطا در {e}')



@bot.callback_query_handler(func=lambda call: call.data == "send_instagram")
def request_instagram_screenshot(call):
    try:
        Gamification.request_instagram_screenshot(call)
    except Exception as e:
        send_massage_safe(call.message.chat.id, f'خطا در {e}')


@bot.callback_query_handler(func=lambda call: call.data == "spin_wheel")
def spin_wheel(call):
    try:
        Gamification.spin_wheel(call)
    except Exception as e:
        send_massage_safe(call.message.chat.id, f'خطا در {e}')


@bot.callback_query_handler(func=lambda call: call.data == "refer_friend")
def refer_friend(call):
    try:
        Gamification.refer_friend(call)
    except Exception as e:
        send_massage_safe(call.message.chat.id, f'خطا در {e}')


# @bot.message_handler(content_types=['photo'])
def check_instagram_tag(message):
    try:
        Gamification.check_instagram_tag(message)
    except Exception as e:
        send_massage_safe(message.chat.id, f'خطا در {e}')


@bot.callback_query_handler(
    func=lambda call: call.data.startswith("confirm_instagram_") or call.data.startswith("reject_instagram_"))
def handle_instagram_confirmation(call):
    try:
        Gamification.handle_instagram_confirmation(call)
    except Exception as e:
        send_massage_safe(call.message.chat.id, f'خطا در {e}')




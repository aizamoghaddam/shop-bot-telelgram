from functools import partial
from config import *
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import database
import re
import string
import random

product_data = {
    'name': '',
    'description': '',
    'price': 0,
    'image': '',
    'category': ''
}

class PanelAdmin:
    def __init__(self, message):
        self.message = message


    def show_panel_admin(self):
        try:
            text = "سلام ب پنل ادمین خوش آمدید"
            markup = InlineKeyboardMarkup()
            markup.row_width = 2
            markup.add(
                InlineKeyboardButton('اضافه کردن محصول', callback_data='Add_product'),
                InlineKeyboardButton('تعداد یوزر های ربات', callback_data='Show_number_users'),
                InlineKeyboardButton('ارسال پیام همگانی', callback_data='Send_broadcast'),
                InlineKeyboardButton('قفل کردن چنل', callback_data='Set_Channel'),
                InlineKeyboardButton('حذف چنل', callback_data='Remove_channel'),
                InlineKeyboardButton('حذف محصول', callback_data='Remove_product'),
                InlineKeyboardButton('اضاف کردن کتگوری', callback_data='Add_category'),
                InlineKeyboardButton('حذف کردن کتگوری', callback_data='Remove_category'),
                InlineKeyboardButton('ایجاد کد تخفیف', callback_data='create_gift_code_for_admin'),
                InlineKeyboardButton('حذف کردن کد تخفیف', callback_data='remove_gift_code'),
            )
            bot.send_message(self.message.chat.id, text, reply_markup=markup)

        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')


    def add_product(self):
        try:
            bot.send_message(self.message.chat.id, 'اسم محصول رو وارد کن')
            bot.register_next_step_handler(self.message, self.price_product)
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')


    def price_product(self, message):
        try:
            product_data['name'] = message.text
            bot.send_message(message.chat.id,'قیمت محصول را وارد کنید \n دقت کنید قیمت ب صورت عددی و انگلیسی باید باشد\n ب این صورت: 120000')
            bot.register_next_step_handler(message, self.info_product)
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')


    def info_product(self, message):
        try:
            product_data['price'] = int(message.text)
            bot.send_message(message.chat.id, 'مشخصات محصول را وارد کنید')
            bot.register_next_step_handler(message, self.category_product_menu)
        except ValueError:
            try:
                bot.send_message(message.chat.id, 'در وارد کردن قیمت دقت کنید \n از المان های اضافی استفاده نکنید \n قیمت را ب صورت عددی و انگلیسی وارد کنید \n از حروف استفاده نکنید \n نحوه درست وارد کردن قیمت : 120000')
                bot.register_next_step_handler(message, self.info_product)
            except Exception as e:
                send_massage_safe(self.message.chat.id, f'خطا در {e}')


    def category_product_menu(self, message):
        try:

            product_data['description'] = message.text
            markup = InlineKeyboardMarkup()
            markup.row_width = 2
            markup.add(
                InlineKeyboardButton('بله', callback_data='add_category_for_product_yes'),
                InlineKeyboardButton('خیر', callback_data='no_category'),
            )
            bot.send_message(message.chat.id, 'کتگوری هم میخوای اضاف کنی برای محصول؟', reply_markup=markup)

        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')


    def get_category(self):
        try:

            bot.send_message(self.message.chat.id, 'کتگوری محصول رو بفرست')
            bot.register_next_step_handler(self.message, self.image_product_menu)

        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')


    def image_product_menu(self, message):
        try:
            if isinstance(message, str):
                product_data['category'] = message
            else:
                product_data['category'] = message.text
            markup = InlineKeyboardMarkup()
            markup.row_width = 2
            markup.add(
                InlineKeyboardButton('بله', callback_data='add_image_for_product_yes'),
                InlineKeyboardButton('خیر', callback_data='add_image_for_product_no'),
            )
            bot.send_message(self.message.chat.id, 'عکس هم میخوای اضاف کنی برای محصول؟', reply_markup=markup)

        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')


    def get_image(self):
        try:
            bot.send_message(self.message.chat.id, 'عکس محصول رو بفرست')
            bot.register_next_step_handler(self.message, self.save_product_with_image)

        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')


    def save_product_with_image(self, message):
        try:

            conn = database.connect_online_shop_db()
            cur = conn.cursor()

            cur.execute("SELECT COALESCE(MAX(id), 0) FROM products;")
            last_id = cur.fetchone()[0]
            new_id = last_id + 1



            new_name = f'images/product_image_{new_id}.jpg'

            cur.close()
            conn.close()

            if message.content_type == 'photo':
                photo = message.photo[-1]
                file_info = bot.get_file(photo.file_id)
                download_file = bot.download_file(file_info.file_path)
                with open(new_name, 'wb') as new_file:
                    new_file.write(download_file)
                    product_data['image'] = new_name
                    print(product_data)
                    database.save_product(product_data)
                    bot.send_message(message.chat.id, 'محصول با موفقیت زخیره شد')
            else:
                bot.send_message(message.chat.id, 'لطفا ی عکس بفرستید!')
                bot.register_next_step_handler(message, self.save_product_with_image)

        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')

    def save_product_without_image(self):
        try:
            database.save_product(product_data)
            bot.send_message(self.message.chat.id, 'محصول با موفقیت زخیره شد')

        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')



    def show_number_user(self):
        try:
            conn = database.connect_online_shop_db()
            cur = conn.cursor()

            cur.execute("SELECT id FROM users ORDER BY id DESC LIMIT 1;")
            last_id = cur.fetchone()

            bot.send_message(self.message.chat.id, f' تعداد کسانی ک تا الان وارد ربات شده اند : {last_id}')
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')


    def get_broadcast(self):
        try:
            bot.send_message(self.message.chat.id, 'پیامت رو بفرست برای ارسال دقت کن ک این پیام قابل ویرایش نیست و برای همه یوزر ها ارسال میشه')
            bot.register_next_step_handler(self.message, self.send_broadcast)
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')

    def send_broadcast(self, message):
        try:
            message_text = message.text

            conn = database.connect_online_shop_db()
            cur = conn.cursor()

            cur.execute("SELECT chat_id FROM users;")
            chat_ids = cur.fetchall()
            numbers = 0
            for chat_id in chat_ids:

                try:
                    bot.send_message(chat_id[0], message_text)
                    numbers += 1
                except Exception as e:
                    print(f"خطا در ارسال پیام به {chat_id[0]}: {e}")
                finally:
                    if cur:
                        cur.close()
                    if conn:
                        conn.close()

            bot.send_message(message.chat.id, f'ارسال پیام ب {numbers} یوزر موفقیت آمیز بود ')

        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')


    def get_button_name_for_set_channel(self):
        try:
            bot.send_message(self.message.chat.id, 'اسمی ک میخوای روی دکمه شیشه ای باشه رو بفرست')
            bot.register_next_step_handler(self.message, self.get_id_for_set_channel)
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')


    def get_id_for_set_channel(self, name_button):
        try:
            bot.send_message(self.message.chat.id, 'ایدی چنل رو بفرست بدون @\n\n'
                                                   '@florktv => ❌\n'
                                                   'florktv => ✅')
            bot.register_next_step_handler(self.message, partial(self.set_channel, name_button=name_button))
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')

    def set_channel(self, id_channel, name_button):
        try:
            CHANNEL_IDS[name_button.text] =  id_channel.text
            bot.send_message(self.message.chat.id, 'چنل با موفقیت قفل شد')
        except Exception as e:
            try:
                bot.send_message(self.message.chat.id, f'خطا در {e}')
            except Exception as e:
                send_massage_safe(self.message.chat.id, f'خطا در {e}')

    def get_info_for_remove_channel(self):
        try:
            bot.send_message(self.message.chat.id, 'اسم دکمه رو بفرست')
            bot.register_next_step_handler(self.message, self.remove_channel)
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')

    def remove_channel(self, message):
        try:
            for name_channel in CHANNEL_IDS:
                if message.text == name_channel:
                    CHANNEL_IDS.pop(name_channel)
                    bot.send_message(message.chat.id, 'چنل با موفقیت حذف شد')

                else:
                    bot.send_message(self.message.chat.id, 'چنل پیدا نشد مطمعنی درست نوشتی؟ باید اسمی ک روی دکمه شیشه ای هست وارد کنی')
        except Exception as e:
            print(e)
            # send_massage_safe(self.message.chat.id, f'خطا در {e}')


    def get_id_for_remove_products(self):
        try:
            bot.send_message(self.message.chat.id, 'آیدی دقیق محصول برای حذف رو بفرست')
            bot.register_next_step_handler(self.message, self.remove_products)
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')

    def remove_products(self, message):
        try:
            id = int(message.text)
            database.delete_product(id)
            bot.send_message(self.message.chat.id, 'محصول حذف شد')
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')

    def get_category_name_for_delete(self):
        try:
            bot.send_message(self.message.chat.id, 'نام کتگوری رو بفرست')
            bot.register_next_step_handler(self.message, self.remove_category)
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')

    def remove_category(self, message):
        try:
            database.delete_category(message.text)
            bot.send_message(self.message.chat.id, 'کتگوری با موفقیت حذف شد')
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')

    def get_name_for_add_category_to_database(self):
        try:
            bot.send_message(self.message.chat.id, 'اسم کتگوری رو بفرست')
            bot.register_next_step_handler(self.message, self.add_category_to_database)
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')


    def add_category_to_database(self, message):
        try:
            database.save_category(message.text)
            bot.send_message(self.message.chat.id, 'کتگوری با موفقیت اضاف شد')
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')

    def Reply_to_the_customer_in_the_purchase_completion_panel(self, message):
        try:
            customer_chat_id = int(re.sub(r'[^0-9]', '', message.data))
            bot.send_message(message.message.chat.id, 'شما در حال پاسخ ب یوزر هستید پیام خود را ارسال کنید!')
            bot.register_next_step_handler(self.message, partial(self.send_reply_to_the_customer_in_the_purchase_completion_panel, customer_chat_id=customer_chat_id))
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')

    def send_reply_to_the_customer_in_the_purchase_completion_panel(self, message, customer_chat_id):
        try:
            bot.send_message(customer_chat_id, f'پاسخ از سمت ادمین ب تکمیل خرید شما: \n\n{message.text}')
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')

    def create_gift_code_for_admin(self):
        try:
            chars = string.ascii_letters + string.digits
            var1 = "1" + ''.join(random.choices(chars, k=4))
            var2 = "2" + ''.join(random.choices(chars, k=4))
            bot.send_message(self.message.chat.id, f"کد تخفیف های ساخته شده ؛ \n\n کد تخفیف ده درصد : {var1}\n\n کد تخفیف ۲۰ درصد: {var2}")
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')

    def get_code_for_remove_gift_code(self):
        try:
            bot.send_message(self.message.chat.id, 'کد تخفیفی ک میخوای حذف کنم رو بفرست')
            bot.register_next_step_handler(self.message, self.remove_gift_code)
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')

    def remove_gift_code(self, message):
        try:
            code = message.text

            conn = database.connect_online_shop_db()
            cursor = conn.cursor()

            cursor.execute("SELECT id, gifts FROM users WHERE gifts::text LIKE %s", (f'%{code}%',))
            rows = cursor.fetchall()

            for row in rows:
                user_id = row[0]
                gifts = row[1]


                updated_gifts = [gift for gift in gifts if code not in gift]


                cursor.execute("UPDATE users SET gifts = %s WHERE id = %s", (updated_gifts, user_id))
                print(f"✅ User {user_id} updated!")

            conn.commit()
            cursor.close()
            conn.close()

        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')


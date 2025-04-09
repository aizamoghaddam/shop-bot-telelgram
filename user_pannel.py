"""
add to cart and setting sing up or information users
"""
from functools import partial

from sympy.physics.units.definitions.dimension_definitions import information
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, InlineQueryResultArticle, InputTextMessageContent
from config import *
import re
import telebot
import psycopg2
import database






class UserPanel:
    def __init__(self, message):
        self.message = message


    def add_to_cart(self, data):
        try:
            id = int(re.sub(r'[^0-9]', '', data))
            chat_id = str(self.message.chat.id)

            conn =database.connect_online_shop_db()
            cur = conn.cursor()

            cur.execute("UPDATE users SET cart = COALESCE(cart, '{}') WHERE chat_id = %s", (chat_id,))

            cur.execute("UPDATE users SET cart = array_append(cart, %s) WHERE chat_id = %s", (id, chat_id))
            conn.commit()

            cur.close()
            conn.close()

            bot.send_message(self.message.chat.id, 'محصول ب سبد خرید با موفقیت اضاف شد')

        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')

    def show_product_in_cart(self):
        try:
            chat_id = str(self.message.chat.id)

            conn = database.connect_online_shop_db()
            cur = conn.cursor()

            cur.execute("SELECT cart FROM users WHERE chat_id = %s", (chat_id,))
            cart = cur.fetchone()

            if cart is not None and cart[0]:
                cart_items = cart[0]
                markup = InlineKeyboardMarkup(row_width=2)
                for item in cart_items:
                    cur.execute("SELECT name FROM products WHERE id = %s", (item,))
                    name = cur.fetchone()

                    markup.add(InlineKeyboardButton(f'  محصول با نام: {name[0]}', callback_data=f'show_product_with_id_in_cart{item}'))

                bot.send_message(self.message.chat.id, 'محصولات در سبد خرید:', reply_markup=markup)
            else:
                bot.send_message(self.message.chat.id, 'محصولی ب سبد خرید اضاف نکرده اید')
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')



    def show_product_with_id(self, data):
        try:
            id = int(re.sub(r'[^0-9]', '', data))
            chat_id = str(self.message.chat.id)
            search_id = f'{id}'

            conn = database.connect_online_shop_db()
            cur = conn.cursor()

            cur.execute("SELECT name, price, description, image FROM products WHERE id = %s", (search_id,))

            results = cur.fetchall()

            if results:
                markup = InlineKeyboardMarkup()
                markup.add(
                    InlineKeyboardButton('حذف از سبد خرید', callback_data=f'remove_from_cart{id}'),
                    InlineKeyboardButton('تکمیل خرید', callback_data=f'Complete_the_purchase{id}'),
                )
                for row in results:
                    title = row[0]
                    price = row[1]
                    description = row[2]
                    image_path = row[3]
                    caption = (f"name: {title}\n\ncaption={description}\n\nprice: {price}")

                    if image_path:
                        bot.send_photo(self.message.chat.id, open(image_path, 'rb'), caption=caption, reply_markup=markup)
                    else:
                        bot.send_message(self.message.chat.id, caption, reply_markup=markup)
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')


    def remove_from_cart(self, data):
        try:
            id = int(re.sub(r'[^0-9]', '', data))
            chat_id = str(self.message.chat.id)
            search_id = f'{id}'

            conn = database.connect_online_shop_db()
            cur = conn.cursor()

            cur.execute("""
                UPDATE users 
                SET cart = array_remove(cart, %s)
                WHERE chat_id = %s
            """, (search_id, chat_id))

            conn.commit()

            cur.close()
            conn.close()
            bot.send_message(self.message.chat.id, 'محصول از سبد خرید حذف شد')

        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')

    def show_menu_gift_code(self):
        print(
            f"Inside show_menu_gift_code: product_id={product_id}, chat_id={chat_id_for_complete_the_purchase}")
        markup = InlineKeyboardMarkup(row_width=2)
        markup.add(
            InlineKeyboardButton('بله', callback_data='get_gift_code'),
            InlineKeyboardButton('خیر', callback_data='dont_have_gift_code'),
        )
        bot.send_message(self.message.chat.id, 'کد تخفیف میخوای اعمال کنی؟', reply_markup=markup)

    def get_gift_code(self):
        msg = bot.send_message(self.message.chat.id, 'کد تخفیف رو بفرست')
        bot.register_next_step_handler(msg, self.save_gift_code)

    def dont_have_gift_code(self):
        self.save_gift_code(message=None)  # تابع بعدی رو بدون کد صدا بزن

    def save_gift_code(self, message):
        if message:
            code = message.text
        else:
            code = "ندارم"

        print(f"Saving gift code: product_id={product_id}, chat_id={chat_id_for_complete_the_purchase}")
        self.finalize_purchase(code)

    def finalize_purchase(self, code):
        # بررسی مقداردهی به متغیرها
        print(f"finalize_purchase: product_id={product_id}, chat_id={chat_id_for_complete_the_purchase}")

        if product_id is None or chat_id_for_complete_the_purchase is None:
            print("Error: product_id or chat_id is None.")
            return  # جلوگیری از ادامه فرآیند اگر مقادیر مقداردهی نشده‌اند.

        conn = database.connect_online_shop_db()
        cur = conn.cursor()

        # دریافت اطلاعات محصول
        cur.execute("SELECT name, price, description, image FROM products WHERE id = %s", (product_id,))
        product = cur.fetchall()

        # دریافت اطلاعات کاربر
        cur.execute("SELECT phone_number, address, username, email, chat_id FROM users WHERE chat_id = %s",
                    (chat_id_for_complete_the_purchase,))
        user_info = cur.fetchone()

        if not (product and user_info):
            bot.send_message(self.message.chat.id, 'خطا در دریافت اطلاعات کاربر یا محصول')
            return

        title, price, description, image_path = product[0]
        phone_number, address, username, email, chat_id = user_info

        caption = (
            f"name: {title}\n"
            f"caption: {description}\n"
            f"price: {price}\n"
            f"address: {address}\n"
            f"username: {username}\n"
            f"email: {email}\n"
            f"code: {code}"
        )


        # if image_path:
        #     with open(image_path, 'rb') as photo:
        #         for admin in ADMIN_IDS:
        #             bot.send_photo(admin, photo, caption=f"ثبت سفارش جدید\n\n{caption}",
        #                            reply_markup=InlineKeyboardMarkup().add(
        #                                InlineKeyboardButton("پاسخ به مشتری", callback_data=f"reply")
        #                            ))

        if image_path:
            for admin in ADMIN_IDS:
                bot.send_photo(admin, open(image_path, 'rb'), caption=f"ثبت سفارش جدید\n\n{caption}",
                   reply_markup=InlineKeyboardMarkup().add(
                           InlineKeyboardButton("پاسخ ب مشتری", callback_data=f"Reply_to_the_customer_in_the_purchase_completion_panel{chat_id}"),
                       ))


    def complete_the_purchase(self, data):
        # تنظیم مقادیر به درستی قبل از ادامه پروسه
        global product_id
        product_id = int(re.sub(r'[^0-9]', '', data))
        global chat_id_for_complete_the_purchase
        chat_id_for_complete_the_purchase = str(self.message.chat.id)

        # بررسی مقادیر پس از تنظیم
        print(f"complete_the_purchase: product_id={product_id}, chat_id={chat_id_for_complete_the_purchase}")

        self.show_menu_gift_code()


        #
        # search_id = f'{id}'
        # conn = database.connect_online_shop_db()
        # cur = conn.cursor()
        #
        # cur.execute("SELECT name, price, description, image FROM products WHERE id = %s", (search_id,))
        #
        # product = cur.fetchall()
        #
        # cur.execute("SELECT phone_number, address, username, email FROM users WHERE chat_id = %s", (chat_id,))
        #
        # user_information = cur.fetchall()
        #
        # if product:
        #     for row in user_information:
        #         phone_number = row[0]
        #         address = row[1]
        #         username = row[2]
        #         email = row[3]
        #     for row in product:
        #         title = row[0]
        #         price = row[1]
        #         description = row[2]
        #         image_path = row[3]
        #         caption = (f"name: {title}\n\ncaption={description}\n\nprice: {price}\n\naddress: {address}\n\nusername: {username}\n\nemail: {email}\n\ncode: {code_}")
        #
        #         if image_path:
        #             for admin in ADMIN_IDS:
        #                 bot.send_photo(admin, open(image_path, 'rb'), caption=f"ثبت سفارش جدید\n\n{caption}",
        #                                reply_markup=InlineKeyboardMarkup().add(
        #                                    InlineKeyboardButton("پاسخ ب مشتری", callback_data=f".۳غ۳۵"),
        #                                ))
        #





        # bot.send_message(user_id, "✅ اسکرین‌شات شما برای تایید ارسال شد. پس از بررسی، کد تخفیف دریافت خواهید کرد!")
        #




    """
        از اینجا ب بعد مربوط ب بخش تنظیمات و ثبت یوزر هست تا جایی ک مشخص میکنم
    """
    def send_menu_user_data(self):
        try:
            chat_id = str(self.message.chat.id)
            markup = InlineKeyboardMarkup(row_width=2)
            markup.add(
                InlineKeyboardButton('نام و نام خوانوادگی', callback_data='in_setting_add_name'),
                InlineKeyboardButton('آدرس', callback_data='in_setting_add_address'),
                InlineKeyboardButton('ایمیل', callback_data='in_setting_add_email'),
                InlineKeyboardButton('شماره تلفن', callback_data='in_setting_add_phone'),
            )

            conn = database.connect_online_shop_db()
            cur = conn.cursor()

            cur.execute("SELECT username, address, email, phone_number FROM users WHERE chat_id = %s", (chat_id,))
            rsult = cur.fetchall()
            for row in rsult:
                name = row[0]
                address = row[1]
                email = row[2]
                phone_number = row[3]



            bot.send_message(self.message.chat.id, f' نام و نام خوانوادگی : {name}\n\n آدرس : {address}\n\n ایمیل : {email}\n\n شماره تلفن : {phone_number}', reply_markup=markup)

            conn.commit()
            cur.close()
            conn.close()

        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')

    def get_name_in_user_panel(self):
        try:
            bot.send_message(self.message.chat.id, 'نام جدید را بفرست')
            bot.register_next_step_handler(self.message, partial(self.information_recording, type='username'))
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')


    def get_address_in_user_panel(self):
        try:
            bot.send_message(self.message.chat.id, 'آدرس جدید را بفرست')
            bot.register_next_step_handler(self.message, partial(self.information_recording, type='address'))
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')


    def get_phone_number_in_user_panel(self):
        try:
            bot.send_message(self.message.chat.id, 'شماره تلفن جدید را بفرست')
            bot.register_next_step_handler(self.message, partial(self.information_recording, type='phone_number'))
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')


    def get_email_in_user_panel(self):
        try:
            bot.send_message(self.message.chat.id, 'ایمیل جدید را بفرست')
            bot.register_next_step_handler(self.message, partial(self.information_recording, type='email'))
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')




    def information_recording(self, data, type):
        try:
            if data.text != '/start':
                chat_id = str(self.message.chat.id)
                field = type
                data = data.text


                conn = database.connect_online_shop_db()
                cur = conn.cursor()

                query = f"""
                    UPDATE users
                    SET {field} = %s
                    WHERE chat_id = %s
                """

                cur.execute(query, (data, chat_id))

                conn.commit()
                bot.send_message(self.message.chat.id, 'اطلاعات با موفقیت آپدیت شد!')
                conn.close()
                cur.close()
            else:
                bot.send_message(self.message.chat.id, 'نام نمیتواند کامند باشد مجدد تلاش کنید!')

        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')


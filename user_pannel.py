"""
add to cart and setting sing up or information users
"""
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
        id = int(re.sub(r'[^0-9]', '', data))
        chat_id = str(self.message.chat.id)

        conn =database.connect_online_shop_db()
        cur = conn.cursor()

        cur.execute("UPDATE users SET cart = COALESCE(cart, '{}') WHERE chat_id = %s", (chat_id,))

        cur.execute("UPDATE users SET cart = array_append(cart, %s) WHERE chat_id = %s", (id, chat_id))
        conn.commit()

        cur.close()
        conn.close()

        bot.send_message(self.message.chat.id, 'ب سبد خرید با موفقیت اضاف شد')


    def show_product_in_cart(self):
        chat_id = str(self.message.chat.id)

        conn = database.connect_online_shop_db()
        cur = conn.cursor()

        cur.execute("SELECT cart FROM users WHERE chat_id = %s", (chat_id,))
        cart = cur.fetchone()

        if cart is not None and cart[0]:
            cart_items = cart[0]
            markup = InlineKeyboardMarkup(row_width=2)
            for item in cart_items:
                markup.add(InlineKeyboardButton(f'محصول با آیدی: {item}', callback_data=f'show_product_with_id_in_cart{item}'))

            bot.send_message(self.message.chat.id, 'محصولات در سبد خرید:', reply_markup=markup)

    def show_product_with_id(self, data):
        id = int(re.sub(r'[^0-9]', '', data))
        chat_id = str(self.message.chat.id)
        search_id = f'{id}'

        conn = database.connect_online_shop_db()
        cur = conn.cursor()

        cur.execute("SELECT name, price, description, image FROM products WHERE id = %s", (search_id,))

        results = cur.fetchall()

        if results:
            markup = InlineKeyboardMarkup()
            markup.add(InlineKeyboardButton('حذف از سبد خرید', callback_data=f'remove_from_cart{id}'))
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


    def remove_from_cart(self, data):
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









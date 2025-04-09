from config import *
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton,InlineQueryResultPhoto, InlineQueryResultArticle, InputTextMessageContent
import database
import json
import re


class Search:
    def __init__(self, message):
        self.message = message


    def send_menu_search_in_all_products(self):
        try:
            text = ('به بخش جست جو در فروشگاه خوش آمدید\n'
                    'در این بخش شما میتوانید بر اساس نام محصول آن را جست جو کنید \n'
                    'فقط کافیست روی دکمه زیر کلیک کنید و نام محصول را بنویسید\n')
            markup = InlineKeyboardMarkup()
            button = InlineKeyboardButton(text='برای شروع جست جو کلیک کنید', switch_inline_query_current_chat='')
            markup.add(button)
            bot.send_message(self.message.chat.id, text, reply_markup=markup)
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')


    def search_with_category(self, category):
        try:
            text = ('به بخش جست جو با کتگوری خوش آمدید\n'
                    'فقط کافیست روی دکمه زیر کلیک کنید تا نتایج کتگوری انتخاب شده'
                    ' ب شما نمایش داده شود')
            category = category.split('_', 1)[1]
            markup = InlineKeyboardMarkup(row_width=2)
            markup.add(
                InlineKeyboardButton(text='برای شروع جست جو کلیک کنید', switch_inline_query_current_chat=f'{category}'),
                )
            bot.send_message(self.message.chat.id, text, reply_markup=markup)
        except Exception as e:
            send_massage_safe(self.message.chat.id, f'خطا در {e}')

    @staticmethod
    @bot.inline_handler(lambda query: len(query.query) > 0)
    def query_text(inline_query):
        query = inline_query.query.lower()

        result = []
        conn = database.connect_online_shop_db()
        cur = conn.cursor()
        search_name = f'{query}'
        # cur.execute("SELECT name, description, price FROM products WHERE name LIKE %s", ('%' + search_name + '%',))
        cur.execute("""
            SELECT id, name, price, description, image, category 
            FROM products 
            WHERE name ILIKE %s OR category ILIKE %s
        """, (f"%{search_name}%", f"%{search_name}%"))

        results = cur.fetchall()



        if results:
            for row in results:
                id = row[0]
                title = row[1]
                price = row[2]
                description = row[3]
                image_path = row[4]
                category = row[5]

                # if image_path:
                #     bot.send_photo(inline_query.from_user.id, image_path)

                result.append(
                    InlineQueryResultArticle(
                        id=id,
                        title=f"{category} - {title}",
                        description=description,
                        input_message_content=InputTextMessageContent(f"🛍️ {id}"),
                    )

                )
        else:
            result.append(
                InlineQueryResultArticle(
                    id="no_results",
                    title="نتیجه‌ای یافت نشد",
                    description="هیچ محصولی پیدا نشد، دوباره امتحان کنید.",
                    input_message_content=InputTextMessageContent("نتیجه‌ای پیدا نشد. لطفاً جستجوی دیگری انجام بدهید.")
                )
            )

        cur.close()
        conn.close()

        bot.answer_inline_query(inline_query.id, result, cache_time=1)



    def do_something_before_send(self, user_id, title):
        try:
            bot.send_message(user_id, f"در حال پردازش اطلاعات محصول {title} ...")
        except Exception as e:
            print(f'خطا در {e}')







@bot.message_handler(func=lambda message: not message.text.startswith('/'))
def handle_product_selection(message):
    try:
        if message.text.startswith("🛍️"):
            result = int(re.sub(r'[^0-9]', '', message.text))
            print(result)




            conn = database.connect_online_shop_db()
            cur = conn.cursor()
            search_id = f'{result}'

            # cur.execute("SELECT name, description, price FROM products WHERE name LIKE %s", ('%' + search_name + '%',))
            cur.execute("SELECT name, price, description, image FROM products WHERE id = %s", (search_id,))

            results = cur.fetchall()


            if results:
                markup = InlineKeyboardMarkup(row_width=2)

                button1 = InlineKeyboardButton('افزودن ب سبد خرید', callback_data=f'Add_to_cart_{search_id}')
                markup.add(button1)
                for row in results:
                    title = row[0]
                    price = row[1]
                    price_int = int(price)
                    price_ = f"{price_int:,}"
                    description = row[2]
                    image_path = row[3]
                    caption = (f"name: {title}\n\ncaption={description}\n\nprice: {price_} تومان ")

                    if image_path:
                        bot.send_photo(message.chat.id, open(image_path, 'rb'), caption=caption, reply_markup=markup)
                    else:
                        bot.send_message(message.chat.id, caption, reply_markup=markup)

    except Exception as e:
        send_massage_safe(message.chat.id, f'خطا در {e}')






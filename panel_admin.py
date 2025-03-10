from config import *
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import database

product_data = {
    'name': '',
    'description': '',
    'price': 230404,
    'image': ''
}

class PanelAdmin:
    def __init__(self, message):
        self.message = message


    def show_panel_admin(self):
        text = "سلام ب پنل ادمین خوش آمدید"
        markup = InlineKeyboardMarkup()
        markup.row_width = 2
        markup.add(
            InlineKeyboardButton('اضافه کردن محصول', callback_data='Add_product')
        )
        bot.send_message(self.message.chat.id, text, reply_markup=markup)


    def add_product(self):
        bot.send_message(self.message.chat.id, 'اسم محصول رو وارد کن')
        bot.register_next_step_handler(self.message, self.info_product)


    def info_product(self, message):
        print(message.text)
        print(message)
        product_data['name'] = message.text
        print(product_data)
        bot.send_message(message.chat.id, 'مشخصات محصول را وارد کنید')
        bot.register_next_step_handler(message, self.image_product_menu)

    def image_product_menu(self, message):
        product_data['description'] = message.text
        markup = InlineKeyboardMarkup()
        markup.row_width = 2
        markup.add(
            InlineKeyboardButton('بله', callback_data='add_image_for_product_yes'),
            InlineKeyboardButton('خیر', callback_data='add_image_for_product_no')
        )
        bot.send_message(message.chat.id, 'عکس هم میخوای اضاف کنی برای محصول؟', reply_markup=markup)


    def get_image(self):
        bot.send_message(self.message.chat.id, 'عکس محصول رو بفرست')
        bot.register_next_step_handler(self.message, self.save_product_with_image)


    def save_product_with_image(self, message):
        conn = database.connect_db()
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

    def save_product_without_image(self):



        bot.send_message(self.message.chat.id, 'محصول با موفقیت زخیره شد')





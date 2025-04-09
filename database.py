import psycopg2
import os


DB_NAME = 'onlineshopdb'
DB_USER = 'onlineshopuser'
DB_PASS = 'aiza0062218'
DB_HOST = 'localhost'
DB_PORT = '5432'

folder_path = "images"

def connect_online_shop_db():
    try:
        conn = psycopg2.connect(
            dbname=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST, port=DB_PORT
        )
        return conn
    except psycopg2.Error as e:
        print("خطا در اتصال به پایگاه داده:", e)
        return None


def create_table_product():
    conn = connect_online_shop_db()
    if conn is None:
        return

    try:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id SERIAL PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                description TEXT,
                price DECIMAL(10,2) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        print("جدول products با موفقیت ایجاد شد.")
    except psycopg2.Error as e:
        print("خطا در ایجاد جدول:", e)
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()





def create_table_user():
    try:
        conn = connect_online_shop_db()
        if conn is None:
            return

        try:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    chat_id TEXT,
                    cart INTEGER[],
                    username TEXT,
                    address TEXT,
                    email TEXT,
                    phone_number TEXT,
                )
            """)
            conn.commit()
            print("جدول user با موفقیت ایجاد شد.")
        except psycopg2.Error as e:
            print("خطا در ایجاد جدول:", e)
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()
    except Exception as e:
        print( f'خطا در {e}')



def create_table_category():
    try:
        conn = connect_online_shop_db()
        if conn is None:
            return

        try:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS categorys (
                    id SERIAL PRIMARY KEY,
                    category TEXT
                )
            """)
            conn.commit()
            print("جدول کتگوری با موفقیت ایجاد شد.")
        except psycopg2.Error as e:
            print("خطا در ایجاد جدول:", e)
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()
    except Exception as e:
        print( f'خطا در {e}')


def add_data_gift_column():
    try:
        conn = connect_online_shop_db()
        cur = conn.cursor()
        cur.execute(
            """
            ALTER TABLE users
            ADD COLUMN IF NOT EXISTS last_used DATE;
            """
        )
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(e)



def add_gift():
    try:
        conn = connect_online_shop_db()
        cur = conn.cursor()
        cur.execute("""
            ALTER TABLE users
            ADD COLUMN IF NOT EXISTS gifts TEXT[];
        """)
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(e)


def add_image_column():
    try:
        conn = connect_online_shop_db()
        cur = conn.cursor()


        cur.execute("ALTER TABLE products ADD COLUMN IF NOT EXISTS image VARCHAR(255);")

        conn.commit()
        print('فیلد ایمیج با موفقت اضاف شد')
        cur.close()
        conn.close()
    except Exception as e:
        print( f'خطا در {e}')
        print('خطا در اضاف کردن فیلد ایمیج')


def add_category_column():
    try:
        conn = connect_online_shop_db()
        cur = conn.cursor()


        cur.execute("ALTER TABLE products ADD COLUMN IF NOT EXISTS category VARCHAR(255);")

        conn.commit()
        print('فیلد کتگوری در تیبل محصولات با موفقیت اضاف شد')
        cur.close()
        conn.close()
    except Exception as e:
        print( f'خطا در {e}')
        print('خطا در اضاف کردن فیلد کتگوری در تیبل محصولات')


def ensure_referrer_column():
    conn = connect_online_shop_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT column_name FROM information_schema.columns
        WHERE table_name = 'users' AND column_name = 'referrer_id';
    """)
    exists = cursor.fetchone()

    if not exists:
        cursor.execute("ALTER TABLE users ADD COLUMN referrer_id TEXT;")
        print("✅ ستون referrer_id اضافه شد.")

    conn.commit()
    conn.close()



def save_product(product_data):
    try:
        conn = connect_online_shop_db()
        cur = conn.cursor()
        cur.execute("INSERT INTO products (name, description, price, image, category) VALUES (%s, %s, %s, %s, %s)",
                    (product_data['name'], product_data['description'], product_data['price'], product_data['image'], product_data['category']))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print( f'خطا در {e}')



def save_category(category_name):
    try:
        conn = connect_online_shop_db()
        cur = conn.cursor()

        cur.execute("INSERT INTO categorys (category) VALUES (%s);", (category_name,))

        conn.commit()

        cur.close()
        conn.close()
    except Exception as e:
        print( f'خطا در {e}')



def delete_product(product_id):
    try:
        conn = connect_online_shop_db()
        cur = conn.cursor()

        cur.execute(f"DELETE FROM products WHERE id = %s", (product_id, ))
        conn.commit()

        product_id_str = str(product_id)

        for filename in os.listdir(folder_path):
            c = filename.split("_")[-1].replace(".jpg", "")
            if filename.split("_")[-1].replace(".jpg", "") == product_id_str:
                file_path = os.path.join(folder_path, filename)
                print(file_path)
                os.remove(file_path)



        cur.close()
        conn.close()
    except Exception as e:
        print( f'خطا در {e}')


def delete_category(name_category):
    try:
        conn = connect_online_shop_db()
        cur = conn.cursor()

        cur.execute('DELETE FROM categorys WHERE category = %s', (name_category, ))

        conn.commit()

        conn.close()
        cur.close()
    except Exception as e:
        print( f'خطا در {e}')




# add_category_column()
# create_table_category()
# create_table_product()
# add_image_column()
# create_table_user()
# add_data_gift_column()
# add_gift()
# ensure_referrer_column()
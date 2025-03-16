import psycopg2

DB_NAME = 'onlineshopdb'
DB_USER = 'onlineshopuser'
DB_PASS = 'aiza0062218'
DB_HOST = 'localhost'
DB_PORT = '5432'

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
    conn = connect_online_shop_db()
    if conn is None:
        return

    try:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                chat_id TEXT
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



def create_table_category():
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



def add_image_column():
    conn = connect_online_shop_db()
    cur = conn.cursor()

    # اضافه کردن فیلد image از نوع VARCHAR برای ذخیره‌ی مسیر عکس
    cur.execute("ALTER TABLE products ADD COLUMN IF NOT EXISTS image VARCHAR(255);")

    conn.commit()
    cur.close()
    conn.close()


def add_category_column():
    conn = connect_online_shop_db()
    cur = conn.cursor()

    # اضافه کردن فیلد image از نوع VARCHAR برای ذخیره‌ی مسیر عکس
    cur.execute("ALTER TABLE products ADD COLUMN IF NOT EXISTS category VARCHAR(255);")

    conn.commit()
    cur.close()
    conn.close()



def save_product(product_data):
    conn = connect_online_shop_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO products (name, description, price, image, category) VALUES (%s, %s, %s, %s, %s)",
                (product_data['name'], product_data['description'], product_data['price'], product_data['image'], product_data['category']))
    conn.commit()
    cur.close()
    conn.close()


def save_category(category_name):
    conn = connect_online_shop_db()
    cur = conn.cursor()

    cur.execute("INSERT INTO categorys (category) VALUES (%s);", (category_name,))

    conn.commit()

    cur.close()
    conn.close()



add_category_column()
# create_table_category()
# create_table_product()
# add_image_column()
# create_table_user()
import sqlite3
import random

def init_test_database(db_path: str):
    """创建orders和customers表，插入10万行模拟数据"""
    conn = sqlite3.connect(db_path)
    conn.execute("DROP TABLE IF EXISTS orders")
    conn.execute("DROP TABLE IF EXISTS customers")
    conn.execute("""
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            amount REAL,
            status TEXT,
            created_at TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE customers (
            id INTEGER PRIMARY KEY,
            name TEXT,
            email TEXT
        )
    """)
    # 插入 customers (1万)
    customers = list(range(1, 10001))
    for cid in customers:
        conn.execute("INSERT INTO customers (id, name, email) VALUES (?, ?, ?)",
                     (cid, f"User{cid}", f"user{cid}@test.com"))
    # 插入 orders (10万)
    statuses = ['pending', 'completed', 'cancelled']
    for _ in range(100000):
        cid = random.choice(customers)
        amt = round(random.uniform(10, 5000), 2)
        status = random.choice(statuses)
        created = f"2025-{random.randint(1,12):02d}-{random.randint(1,28):02d}"
        conn.execute("INSERT INTO orders (customer_id, amount, status, created_at) VALUES (?,?,?,?)",
                     (cid, amt, status, created))
    conn.commit()
    conn.close()
    print(f"数据库初始化完成：{db_path}，orders表100000行，customers表10000行")
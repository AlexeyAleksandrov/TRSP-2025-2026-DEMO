"""
Демонстрационные примеры работы с БД в FastAPI
1. SQLite + FastAPI без SQLAlchemy
2. PostgreSQL + FastAPI без SQLAlchemy
3. CRUD операции
4. Асинхронные CRUD операции
5. Транзакции
"""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from contextlib import asynccontextmanager
import sqlite3
from typing import Optional
import asyncpg
from databases import Database


# Глобальные настройки

# замените на ваши данные PostgreSQL
POSTGRES_URL = "postgresql://postgres:1111@localhost:5432/TRSP_08_DB"
DATABASE_URL = "postgresql://postgres:1111@localhost:5432/TRSP_08_DB"
SQLITE_DB_NAME = "database.sqlite"

# объект для работы с БД через databases
database = Database(DATABASE_URL)


# Управление жизненным циклом приложения (lifespan)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    управление подключением к БД и инициализация таблиц
    выполняется при старте и завершении приложения
    """
    # startup: инициализируем все БД и таблицы
    init_sqlite_db()
    await init_postgres_db()
    await init_users_table()
    await init_products_table()
    await init_orders_table()
    
    # подключаемся к БД для CRUD операций
    await database.connect()
    
    yield  # приложение работает
    
    # shutdown: закрываем соединение
    await database.disconnect()


app = FastAPI(lifespan=lifespan, title="Database Demo API")


# Блок 1: SQLite + FastAPI без SQLAlchemy

# --- Модели ---

class ItemSQLite(BaseModel):
    name: str


# --- Функции работы с БД ---

def get_sqlite_connection():
    """создаем подключение к SQLite"""
    conn = sqlite3.connect(SQLITE_DB_NAME)
    conn.row_factory = sqlite3.Row  # позволяет получать данные в виде словаря
    return conn


def init_sqlite_db():
    """создаем таблицу items для SQLite, если её ещё нет"""
    conn = sqlite3.connect(SQLITE_DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


# --- Роуты ---

@app.post("/sqlite/items", tags=["1. SQLite"])
def create_sqlite_item(item: ItemSQLite):
    """добавление элемента в SQLite"""
    conn = get_sqlite_connection()
    cursor = conn.cursor()
    
    # параметризованный запрос для защиты от SQL-инъекций
    cursor.execute("INSERT INTO items (name) VALUES (?)", (item.name,))
    conn.commit()
    item_id = cursor.lastrowid
    conn.close()
    
    return {"message": "Item added to SQLite", "id": item_id, "name": item.name}


@app.get("/sqlite/items", tags=["1. SQLite"])
def get_all_sqlite_items():
    """получение всех элементов из SQLite"""
    conn = get_sqlite_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items")
    items = cursor.fetchall()
    conn.close()
    
    # преобразуем Row объекты в словари
    return {"items": [dict(item) for item in items]}


# Блок 2: PostgreSQL + FastAPI без SQLAlchemy (asyncpg)

# --- Модели ---

class ItemPostgres(BaseModel):
    name: str


# --- Функции работы с БД ---

async def get_postgres_connection():
    """создаем асинхронное подключение к PostgreSQL"""
    conn = await asyncpg.connect(POSTGRES_URL)
    try:
        yield conn
    finally:
        await conn.close()


async def init_postgres_db():
    """создаем таблицу pg_items для PostgreSQL"""
    conn = await asyncpg.connect(POSTGRES_URL)
    await conn.execute('''
        CREATE TABLE IF NOT EXISTS pg_items (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL
        )
    ''')
    await conn.close()


# --- Роуты ---

@app.post("/postgres/items", tags=["2. PostgreSQL asyncpg"])
async def create_postgres_item(
    item: ItemPostgres, 
    db: asyncpg.Connection = Depends(get_postgres_connection)
):
    """добавление элемента в PostgreSQL через asyncpg"""
    # $1, $2 - параметры в PostgreSQL (защита от SQL-инъекций)
    item_id = await db.fetchval(
        'INSERT INTO pg_items(name) VALUES($1) RETURNING id',
        item.name
    )
    return {"message": "Item added to Pos`t`greSQL", "id": item_id, "name": item.name}


@app.get("/postgres/items", tags=["2. PostgreSQL asyncpg"])
async def get_all_postgres_items(
    db: asyncpg.Connection = Depends(get_postgres_connection)
):
    """получение всех элементов из PostgreSQL"""
    rows = await db.fetch('SELECT id, name FROM pg_items')
    return {"items": [{"id": row["id"], "name": row["name"]} for row in rows]}


# Блок 3: CRUD операции (используем databases library)

# --- Модели ---

class UserBase(BaseModel):
    username: str
    email: str


class UserCreate(UserBase):
    """модель для создания пользователя"""
    pass


class UserReturn(UserBase):
    """модель для возврата данных пользователя"""
    id: int


# --- Функции работы с БД ---

async def init_users_table():
    """создаем таблицу users для CRUD операций"""
    conn = await asyncpg.connect(DATABASE_URL)
    await conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username VARCHAR(255) NOT NULL,
            email VARCHAR(255) NOT NULL
        )
    ''')
    await conn.close()


# --- Роуты ---

@app.post("/users/", response_model=UserReturn, tags=["3. CRUD операции"])
async def create_user(user: UserCreate):
    """CREATE: создание пользователя"""
    query = """
        INSERT INTO users (username, email)
        VALUES (:username, :email)
        RETURNING id
    """
    try:
        user_id = await database.execute(
            query=query,
            values=user.model_dump()
        )
        return UserReturn(id=user_id, **user.model_dump())
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка создания пользователя: {str(e)}"
        )


@app.get("/users/{user_id}", response_model=UserReturn, tags=["3. CRUD операции"])
async def get_user(user_id: int):
    """READ: получение пользователя по ID"""
    query = """
        SELECT id, username, email 
        FROM users 
        WHERE id = :user_id
    """
    try:
        result = await database.fetch_one(
            query=query,
            values={"user_id": user_id}
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка получения пользователя: {str(e)}"
        )
    
    if not result:
        raise HTTPException(
            status_code=404,
            detail="Пользователь не найден"
        )
    
    return UserReturn(**result)


@app.get("/users/", tags=["3. CRUD операции"])
async def get_all_users():
    """READ: получение всех пользователей"""
    query = "SELECT id, username, email FROM users"
    try:
        results = await database.fetch_all(query=query)
        return {"users": [dict(row) for row in results]}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка получения пользователей: {str(e)}"
        )


@app.put("/users/{user_id}", response_model=UserReturn, tags=["3. CRUD операции"])
async def update_user(user_id: int, user: UserCreate):
    """UPDATE: полное обновление пользователя (PUT)"""
    query = """
        UPDATE users
        SET username = :username, email = :email
        WHERE id = :user_id
        RETURNING id, username, email
    """
    values = {
        "user_id": user_id,
        "username": user.username,
        "email": user.email
    }
    
    try:
        result = await database.fetch_one(query=query, values=values)
        
        if not result:
            raise HTTPException(
                status_code=404,
                detail="Пользователь не найден"
            )
        
        return UserReturn(**result)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка обновления пользователя: {str(e)}"
        )


@app.delete("/users/{user_id}", tags=["3. CRUD операции"])
async def delete_user(user_id: int):
    """DELETE: удаление пользователя"""
    query = """
        DELETE FROM users 
        WHERE id = :user_id
        RETURNING id
    """
    try:
        deleted_id = await database.execute(
            query=query,
            values={"user_id": user_id}
        )
        
        if not deleted_id:
            raise HTTPException(
                status_code=404,
                detail="Пользователь не найден"
            )
        
        return {"message": "Пользователь успешно удален", "deleted_id": deleted_id}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка удаления пользователя: {str(e)}"
        )


# Блок 4: Асинхронные CRUD операции

# --- Модели ---

class ProductBase(BaseModel):
    name: str
    price: float
    description: Optional[str] = None


class ProductCreate(ProductBase):
    """модель для создания продукта"""
    pass


class ProductReturn(ProductBase):
    """модель для возврата продукта"""
    id: int


# --- Функции работы с БД ---

async def init_products_table():
    """создаем таблицу products для асинхронных CRUD операций"""
    conn = await asyncpg.connect(DATABASE_URL)
    await conn.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id SERIAL PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            price DECIMAL(10, 2) NOT NULL,
            description TEXT
        )
    ''')
    await conn.close()


# --- Роуты ---

@app.post("/products/", response_model=ProductReturn, tags=["4. Async CRUD"])
async def create_product_async(product: ProductCreate):
    """
    асинхронное создание продукта
    демонстрация неБлокирующих операций с БД
    """
    query = """
        INSERT INTO products (name, price, description)
        VALUES (:name, :price, :description)
        RETURNING id
    """
    try:
        product_id = await database.execute(
            query=query,
            values=product.model_dump()
        )
        return ProductReturn(id=product_id, **product.model_dump())
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка создания продукта: {str(e)}"
        )


@app.get("/products/", tags=["4. Async CRUD"])
async def get_all_products_async():
    """асинхронное получение всех продуктов"""
    query = "SELECT id, name, price, description FROM products"
    try:
        results = await database.fetch_all(query=query)
        return {"products": [dict(row) for row in results]}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка получения продуктов: {str(e)}"
        )


@app.get("/products/{product_id}", response_model=ProductReturn, tags=["4. Async CRUD"])
async def get_product_async(product_id: int):
    """асинхронное получение продукта по ID"""
    query = """
        SELECT id, name, price, description
        FROM products
        WHERE id = :product_id
    """
    try:
        result = await database.fetch_one(
            query=query,
            values={"product_id": product_id}
        )
        
        if not result:
            raise HTTPException(
                status_code=404,
                detail="Продукт не найден"
            )
        
        return ProductReturn(**result)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка получения продукта: {str(e)}"
        )


@app.patch("/products/{product_id}", response_model=ProductReturn, tags=["4. Async CRUD"])
async def update_product_partial_async(product_id: int, price: Optional[float] = None, description: Optional[str] = None):
    """
    асинхронное частичное обновление продукта (PATCH)
    обновляем только переданные поля
    """
    # формируем динамический запрос на основе переданных параметров
    update_fields = []
    values = {"product_id": product_id}
    
    if price is not None:
        update_fields.append("price = :price")
        values["price"] = price
    
    if description is not None:
        update_fields.append("description = :description")
        values["description"] = description
    
    if not update_fields:
        raise HTTPException(
            status_code=400,
            detail="Нет полей для обновления"
        )
    
    query = f"""
        UPDATE products
        SET {', '.join(update_fields)}
        WHERE id = :product_id
        RETURNING id, name, price, description
    """
    
    try:
        result = await database.fetch_one(query=query, values=values)
        
        if not result:
            raise HTTPException(
                status_code=404,
                detail="Продукт не найден"
            )
        
        return ProductReturn(**result)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка обновления продукта: {str(e)}"
        )


@app.delete("/products/{product_id}", tags=["4. Async CRUD"])
async def delete_product_async(product_id: int):
    """асинхронное удаление продукта"""
    query = """
        DELETE FROM products
        WHERE id = :product_id
        RETURNING id
    """
    try:
        deleted_id = await database.execute(
            query=query,
            values={"product_id": product_id}
        )
        
        if not deleted_id:
            raise HTTPException(
                status_code=404,
                detail="Продукт не найден"
            )
        
        return {"message": "Продукт успешно удален", "deleted_id": deleted_id}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка удаления продукта: {str(e)}"
        )


# Блок 5: Транзакции

# --- Модели ---

class OrderBase(BaseModel):
    product_name: str
    quantity: int
    total_price: float


class OrderCreate(OrderBase):
    """модель для создания заказа"""
    pass


class OrderReturn(OrderBase):
    """модель для возврата заказа"""
    id: int


# --- Функции работы с БД ---

async def init_orders_table():
    """создаем таблицы для демонстрации транзакций"""
    conn = await asyncpg.connect(DATABASE_URL)
    
    # таблица заказов
    await conn.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id SERIAL PRIMARY KEY,
            product_name VARCHAR(255) NOT NULL,
            quantity INTEGER NOT NULL,
            total_price DECIMAL(10, 2) NOT NULL
        )
    ''')
    
    # таблица для учета складских остатков
    await conn.execute('''
        CREATE TABLE IF NOT EXISTS inventory (
            id SERIAL PRIMARY KEY,
            product_name VARCHAR(255) UNIQUE NOT NULL,
            stock INTEGER NOT NULL
        )
    ''')
    
    await conn.close()


# --- Роуты ---

@app.post("/inventory/add", tags=["5. Транзакции"])
async def add_inventory(product_name: str, stock: int):
    """добавление товара на склад"""
    query = """
        INSERT INTO inventory (product_name, stock)
        VALUES (:product_name, :stock)
        ON CONFLICT (product_name) 
        DO UPDATE SET stock = inventory.stock + :stock
        RETURNING id, product_name, stock
    """
    try:
        result = await database.fetch_one(
            query=query,
            values={"product_name": product_name, "stock": stock}
        )
        return {"message": "Товар добавлен на склад", "inventory": dict(result)}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка добавления товара: {str(e)}"
        )


@app.get("/inventory/", tags=["5. Транзакции"])
async def get_inventory():
    """получение всех товаров на складе"""
    query = "SELECT id, product_name, stock FROM inventory"
    try:
        results = await database.fetch_all(query=query)
        return {"inventory": [dict(row) for row in results]}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка получения данных склада: {str(e)}"
        )


@app.post("/orders/create", response_model=OrderReturn, tags=["5. Транзакции"])
async def create_order_with_transaction(order: OrderCreate):
    """
    создание заказа с использованием транзакции
    либо выполняются ВСЕ операции, либо ВСЕ откатываются
    
    Процесс:
    1. Проверяем наличие товара на складе
    2. Создаем заказ
    3. Уменьшаем количество товара на складе
    
    Если хотя бы одна операция провалится - все откатится
    """
    async with database.transaction():
        # проверяем наличие товара
        check_query = """
            SELECT stock FROM inventory 
            WHERE product_name = :product_name
            FOR UPDATE
        """
        inventory_item = await database.fetch_one(
            query=check_query,
            values={"product_name": order.product_name}
        )
        
        if not inventory_item:
            raise HTTPException(
                status_code=404,
                detail=f"Товар '{order.product_name}' не найден на складе"
            )
        
        if inventory_item["stock"] < order.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Недостаточно товара на складе. Доступно: {inventory_item['stock']}, запрошено: {order.quantity}"
            )
        
        # создаем заказ
        create_order_query = """
            INSERT INTO orders (product_name, quantity, total_price)
            VALUES (:product_name, :quantity, :total_price)
            RETURNING id
        """
        order_id = await database.execute(
            query=create_order_query,
            values=order.model_dump()
        )
        
        # уменьшаем количество на складе
        update_inventory_query = """
            UPDATE inventory
            SET stock = stock - :quantity
            WHERE product_name = :product_name
        """
        await database.execute(
            query=update_inventory_query,
            values={"product_name": order.product_name, "quantity": order.quantity}
        )
        
        # если мы дошли до этой точки - все операции выполнились успешно
        return OrderReturn(id=order_id, **order.model_dump())


@app.get("/orders/", tags=["5. Транзакции"])
async def get_all_orders():
    """получение всех заказов"""
    query = "SELECT id, product_name, quantity, total_price FROM orders"
    try:
        results = await database.fetch_all(query=query)
        return {"orders": [dict(row) for row in results]}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка получения заказов: {str(e)}"
        )


@app.post("/orders/rollback-demo", tags=["5. Транзакции"])
async def demonstrate_rollback(product_name: str, quantity: int):
    """
    откат транзакции
    намеренно вызываем ошибку после изменения данных
    """
    try:
        async with database.transaction():
            # пытаемся уменьшить количество товара
            update_query = """
                UPDATE inventory
                SET stock = stock - :quantity
                WHERE product_name = :product_name
                RETURNING stock
            """
            result = await database.fetch_one(
                query=update_query,
                values={"product_name": product_name, "quantity": quantity}
            )
            
            if not result:
                raise HTTPException(
                    status_code=404,
                    detail="Товар не найден"
                )
            
            # намеренно вызываем ошибку - транзакция откатится
            raise Exception("Симуляция ошибки - все изменения будут отменены!")
            
    except Exception as e:
        return {
            "message": "Транзакция откачена из-за ошибки",
            "error": str(e),
            "info": "Все изменения в БД были отменены"
        }

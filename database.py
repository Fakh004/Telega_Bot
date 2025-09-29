import asyncpg 


class DatabaseConfig : 

    def __init__(self,username , password , db_name , host = 'localhost' , port : int = 5432):
        self.username = username 
        self.password = password
        self.db_name = db_name 
        self.host = host
        self.port = port
        self.pool = None

    async def connect (self):
        try: 
            self.pool =  await asyncpg.create_pool(
                user=self.username,
                password=self.password,
                database=self.db_name,
                host=self.host,
                port=self.port
            )
        except Exception as e:
            print("Error from connect !!!", e)

    async def close(self):
        if self.pool:
            await self.pool.close()

    async def create_tables(self):
        try:
            async with self.pool.acquire() as conn:
                await conn.execute("""
                    CREATE TABLE  IF NOT EXISTS users (
                        id SERIAL PRIMARY KEY,
                        telegram_id BIGINT UNIQUE,
                        username VARCHAR(255),
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        is_admin BOOLEAN DEFAULT FALSE
                    );

                    CREATE TABLE  IF NOT EXISTS Product (
                        id SERIAL PRIMARY KEY,
                        name VARCHAR(255),
                        description TEXT,
                        price NUMERIC(10, 2),
                        quantity INTEGER,
                        image TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );

                    CREATE TABLE  IF NOT EXISTS Cart (
                        id SERIAL PRIMARY KEY,
                        user_id INTEGER REFERENCES users(id),
                        product_id INTEGER REFERENCES Product(id),
                        quantity INTEGER,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );      
                """)
        except Exception as e:
            print("Error from create_tables !!!!", e)


class User : 
    def __init__(self , username , telegram_id , db : DatabaseConfig):
        self.username = username
        self.telegram_id = telegram_id
        self.db = db
    async def save(self):
        try:
            async with self.db.pool.acquire() as conn:
                await conn.execute("""
                    INSERT INTO users (username ,telegram_id) VALUES ($1 ,$2)
                """, self.username, self.telegram_id)
        except Exception as e:
            print("Error from save!!!!", e)


    async def exist (self):
        try :
            async with self.db.pool.acquire () as conn : 
                user = await conn.fetchval ("""
                    SELECT id FROM users WHERE telegram_id=$1;
 """ , self.telegram_id)
                return user
        except Exception as e  : 
            print ("Error from  exist " , e )

    
    async def is_admin  (self):
        try :
            async with self.db.pool.acquire () as conn : 
                user = await conn.fetchval ("""
                    SELECT is_admin  FROM users WHERE telegram_id=$1;
 """ , self.telegram_id)
                return user
        except Exception as e  : 
            print ("Error from  exist " , e )


class User : 
    def __init__(self , username , telegram_id , db : DatabaseConfig):
        self.username = username
        self.telegram_id = telegram_id
        self.db = db
    async def save(self):
        try:
            async with self.db.pool.acquire() as conn:
                await conn.execute("""
                    INSERT INTO users (username ,telegram_id) VALUES ($1 ,$2)
                """, self.username, self.telegram_id)
        except Exception as e:
            print("Error from save!!!!", e)


    async def exist (self):
        try :
            async with self.db.pool.acquire () as conn : 
                user = await conn.fetchval ("""
                    SELECT id FROM users WHERE telegram_id=$1;
 """ , self.telegram_id)
                return user
        except Exception as e  : 
            print ("Error from  exist " , e )

    
    async def is_admin  (self):
        try :
            async with self.db.pool.acquire () as conn : 
                user = await conn.fetchval ("""
                    SELECT is_admin  FROM users WHERE telegram_id=$1;
 """ , self.telegram_id)
                return user
        except Exception as e  : 
            print ("Error from  exist " , e )

class Product : 

    def __init__(self, name : str , description : str  , price : int , quantity : int , db:DatabaseConfig):
        self.name = name 
        self.description = description
        self.price = price 
        self.quantity = quantity
        self.db= db

    async def seve_product (self):
        try :
            async with self.db.pool.acquire() as conn: 
                await conn.execute (""" 
                    INSERT INTO Product (name , description , price , quantity  )  VALUES ($1 ,$2, $3 ,$4 )
""",self.name , self.description , int(self.price) , int (self.quantity),)
        except Exception as e : 
            print ("Error from sev_produck!!!", e)

    @classmethod
    async def get_all_products (cls ,db:DatabaseConfig):
        try:
            async with db.pool.acquire() as conn:
                products = await conn.fetch("""
                    SELECT * FROM Product
                """)
            return products
        except Exception as e:
            print("Error from get all products !!!!", e)


    @classmethod 
    async def delete_product (cls, product_id, db: DatabaseConfig):
        try:
            async with db.pool.acquire() as conn:
                await conn.execute('''
                    DELETE FROM Product WHERE id=$1
                ''', product_id)
        except Exception as e:
            print("Error from delete product !!!!", e)

    @classmethod
    async def update_product (cls ,name , description , price ,  quantity , product_id , db:DatabaseConfig):
        try:
            async with db.pool.acquire() as conn:
                await conn.execute("""
                    UPDATE Product 
                    SET name=$1, description=$2, price=$3, quantity=$4 WHERE id=$5
                """, name, description, int(price), int(quantity), product_id)
        except Exception as e:
            print("Error from update product !!!!", e)


class Cart : 
     
    def __init__(self, user_id , product_id , quantity , db: DatabaseConfig):
        self.user_id = user_id
        self.produckt_id = product_id
        self.quantity = quantity
        self.db = db 

    async def get_all_products (cls ,db:DatabaseConfig):
        try:
            async with db.pool.acquire() as conn:
                products = await conn.fetch("""
                    SELECT * FROM Product
                """)
            return products
        except Exception as e:
            print("Error from get all products !!!!", e)

    @classmethod
    async def add_produckt_to_cart( cls ,user_id , product_id , quantity  , db:DatabaseConfig ):
        try:
            async with db.pool.acquire() as conn:
                await conn.execute("""
                      INSERT INTO Cart (user_id, product_id, quantity)
                    VALUES ((SELECT id FROM users WHERE telegram_id = $1), $2, $3)
            """,user_id , product_id ,quantity)
                await conn.execute("""
    UPDATE product SET quantity = quantity - $1 WHERE id = $2
""", quantity, product_id)
        except Exception as e :
            print ("ERROR FROM add_produckt_to_cart !! " , e)
   
    @classmethod 
    async def see_to_cart ( cls , telegram_id ,  db: DatabaseConfig):
        try:
            async with db.pool.acquire() as conn:
                get = await conn.fetch ("""
                SELECT
                u.username,
                c.quantity,
                p.price
            FROM cart c
            JOIN users u ON c.user_id = u.id
            JOIN product p ON c.product_id = p.id
            WHERE u.telegram_id = $1;
        """, telegram_id)
            return get
        except Exception as e :
            print ("Eroro from see_to_cart"  ,e)

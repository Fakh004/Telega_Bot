from aiogram import Bot , Dispatcher 
from aiogram.types import (Message, ReplyKeyboardMarkup , KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton , CallbackQuery)
from aiogram.filters import Command 
from aiogram.fsm.context import FSMContext
from database import DatabaseConfig , User , Product , Cart
from state import State_name , StateProduck , StateUpdateProduckt
import asyncio


bot = Bot ("7368305222:AAEWhRLA-OmuH70ebtysD3-g7ONbpBTqV_4")
dp = Dispatcher ()

db = DatabaseConfig(
    username="postgres",
    password="12345678",
    db_name="Bot_Aptek"
)


admin_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="➕Добавление нового продукта"),
         KeyboardButton(text="👀Просмотр списка ператов") ] 
    ], 
    resize_keyboard=True
)

user_keyboard = ReplyKeyboardMarkup (
    keyboard= [
        [KeyboardButton(text="👀Просмотр списка медикаментов")] 
    ],
    resize_keyboard=True 
    
    )

# ---------------------------------------------------------------------------------------


@dp.message(Command("start")) 
async def start_handler(msg: Message , state : FSMContext):
    if msg. from_user. first_name is None or msg. from_user. last_name is None:
        await state.set_state (State_name.full_name)
        await msg.answer ("Enter your fullname" ,)
        return
    fullname = msg.from_user.first_name + " " + msg.from_user.last_name
    user = User (
        username=fullname ,
        telegram_id = msg.from_user.id,
        db=db
    )

    if  await user.is_admin():
        keyboard = admin_keyboard
    else:
        keyboard = user_keyboard

    if await  user.exist():
        await msg.answer (' Добро пожаловать в бот Telebot ! ' , reply_markup=keyboard)
        return
    
    await user.save()
    await msg.answer ('Регистрируйтесь в нашем боте!')
    

@dp.message (State_name.full_name)
async def full_name (msg: Message , state : FSMContext):
    await state.update_data (fullname = msg.text)
    data = await state.get_data()
    user = User (
        username=data["fullname"], 
        telegram_id=msg.from_user.id,
        db=db

    )

    if await user.is_admin():
        keyboard = admin_keyboard
    else:
        keyboard = user_keyboard
    

    if await  user.exist():
        await msg.answer (' Добро пожаловать в бот Telebot ! ' , reply_markup=keyboard)
        await state.clear()
        return

    await user.save()
    await msg.answer ('Регистрируйтесь в нашем боте!', reply_markup=keyboard)
    await state.clear()


# -------------------------------------------------------------------------------------------

@dp.message(lambda m : m.text ==  "➕Добавление нового продукта")
async def add_produck_name (msg:Message , state : FSMContext):
    await state.set_state(StateProduck.name)
    await msg.answer ("Введите название лекарство")

@dp.message (StateProduck.name)
async def  add_produck_description (msg:Message , state : FSMContext):
    await state.update_data(name=msg.text)
    await state.set_state (StateProduck.description)
    await msg.answer ('Введите описание лекарства')

@dp.message (StateProduck.description)
async def add_produck_price (msg:Message , state : FSMContext):
    await state.update_data (description = msg.text)
    await state.set_state (StateProduck.price)
    await msg.answer ("Введите цену для лекарства")

@dp.message (StateProduck.price)
async def add_produck_quantity (msg:Message , state : FSMContext): 
    await state.update_data (price = msg.text)
    await state.set_state (StateProduck.quantity)
    await msg.answer ("Введите количество лекарства")

@dp.message (StateProduck.quantity)
async def finish_add_produck (msg:Message , state : FSMContext):
    await state.update_data (quantity = msg.text)
    get = await state.get_data()
    produck = Product (
        name= get ['name'],
        description=get['description'],
        price=get['price'],
        quantity=get['quantity'],
        db=db
    )

    await msg.answer("Вы добавили лекарства ✅")
    await produck.seve_product()
    await state.clear()

# =-----------------------------------------------------------------------------------------------

@dp.message(lambda m : m.text =='👀Просмотр списка ператов')
async def see_all_products (msg :Message):
    all_products = await Product.get_all_products (db)
    for produckt in all_products : 
        produckt_buuton = InlineKeyboardMarkup (
            inline_keyboard=[
                [InlineKeyboardButton(text='Обновление информации о продукте', callback_data=f'Обновление информации о продукте-{produckt['id']}')],
                [InlineKeyboardButton(text="Удаление продукта",callback_data=f'Удаление продукта-{produckt['id']}')]
            ]
        )
        await msg.answer (f'{produckt['name']}---{produckt['description']}---{produckt['Price-->']['price']}---{produckt['quantity']}', reply_markup=produckt_buuton)


@dp.callback_query (lambda m : m.data.startswith ('Удаление продукта'))
async def delete_product (clb: CallbackQuery):
    product_id = int(clb.data.split("-")[1])
    await Product.delete_product (product_id,db)
    await clb.answer ("Лекарства удален ✅" ,show_alert=True)

# -------------------------------------------------------------------------------------------------

@dp.callback_query(lambda clb : clb.data.startswith ("Обновление информации о продукте") )
async def update_produckt (clb :CallbackQuery , state : FSMContext):
    product_id = int(clb.data.split("-")[1])
    await state.update_data (product_id=product_id)
    await state.set_state (StateUpdateProduckt.name)
    await clb.message.answer ("Введите новое название лекарство")

@dp.message (StateUpdateProduckt.name)
async def  add_produck_description (msg:Message , state : FSMContext):
    await state.update_data(name=msg.text)
    await state.set_state (StateUpdateProduckt.description)
    await msg.answer ('Введите новое описание лекарства')

@dp.message (StateUpdateProduckt.description)
async def add_produck_price (msg:Message , state : FSMContext):
    await state.update_data (description = msg.text)
    await state.set_state (StateUpdateProduckt.price)
    await msg.answer ("Введите новое цену для лекарства")

@dp.message (StateUpdateProduckt.price)
async def add_produck_quantity (msg:Message , state : FSMContext): 
    await state.update_data (price = msg.text)
    await state.set_state (StateUpdateProduckt.quantity)
    await msg.answer ("Введите новое количество лекарства ")


@dp.message (StateUpdateProduckt.quantity)
async def finish_add_produck (msg:Message , state : FSMContext):
    await state.update_data (quantity = msg.text)
    get = await state.get_data()
    await Product.update_product(
        
        name= get ['name'],
        description=get['description'],
        price=get['price'],
        quantity=get['quantity'],
        product_id=get['product_id'] ,
        db=db
       
    )

    await msg.answer("Вы  обновили  лекарства ✅")
    await state.clear()

# -------------------------------------------------------------------------------------------------

@dp.message (lambda m : m.text == "👀Просмотр списка медикаментов")
async def see_product (msg:Message):
    all_products = await Product.get_all_products (db)
    await msg.answer ("Все проипорати 💊 ")
    for produckt in all_products : 
        produckt_buuton = InlineKeyboardMarkup (
            inline_keyboard=[
                [InlineKeyboardButton(text="Добавление медикамента в корзину",callback_data=f'Добавление медикамента в корзину-{produckt['id']}')],
                [InlineKeyboardButton(text='Просмотр содержимого корзины 🛒', callback_data=f'Просмотр содержимого корзины-{produckt['id']}')]
            ]
        )
        await msg.answer (f'{produckt['name']}---{produckt['description']}---{produckt['price']}---{produckt['quantity']}', reply_markup=produckt_buuton)


@dp.callback_query (lambda m : m.data.startswith('Добавление медикамента в корзину'))
async def add_to_cart (clb: CallbackQuery):
    product_id = int(clb.data.split("-")[1])
    try:
        await Cart.add_produckt_to_cart(user_id=clb.from_user.id, product_id=product_id, quantity=1, db=db)
        await clb.message.answer("✅ Лекарство добавлено в корзину!", show_alert=True)
    except Exception as e:
        await clb.message.answer(f"❌ Ошибка: {e}", show_alert=True)


@dp.callback_query(lambda m: m.data.startswith('Просмотр содержимого корзины'))
async def see_cart(clb: CallbackQuery):
        get_cart = await Cart.see_to_cart(telegram_id=clb.from_user.id, db=db)
        for cart in get_cart:
            username = cart['username']
            quantity = cart["quantity"]
            price = cart["price"]
        
            
        await clb.message.answer(f"👤 Пользователь: {username} , 📦 Кол-во: {quantity}, 💰 Цена за штуку: {price}₽")


async def main():
    await db.connect()
    await db.create_tables()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

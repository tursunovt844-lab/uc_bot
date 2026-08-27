from aiogram import Router, F, Bot
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

import database as db
from config import ADMIN_ID, CARD_NUMBER, CARD_OWNER, UC_PACKAGES
from keyboards import packages_kb, admin_order_kb
from states import OrderStates

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        f"👋 Assalomu alaykum, <b>{message.from_user.first_name}</b>!\n\n"
        "🎮 <b>PUBG Mobile UC Do'koni</b>ga xush kelibsiz!\n"
        "Quyidagi paketlardan birini tanlang 👇",
        reply_markup=packages_kb(),
    )
    await state.set_state(OrderStates.choosing_package)


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Buyurtma bekor qilindi. Qaytadan boshlash uchun /start bosing.")


@router.callback_query(F.data.startswith("pkg_"))
async def choose_package(callback: CallbackQuery, state: FSMContext):
    pkg_id = int(callback.data.split("_")[1])
    package = next((p for p in UC_PACKAGES if p["id"] == pkg_id), None)
    if not package:
        await callback.answer("Paket topilmadi", show_alert=True)
        return

    await state.update_data(package=package)
    price_fmt = f"{package['price']:,}".replace(",", " ")
    await callback.message.edit_text(
        f"✅ Tanlandi: <b>{package['amount']} UC</b> — {price_fmt} so'm\n\n"
        "🆔 Endi PUBG Mobile ID raqamingizni yuboring.\n"
        "(Bekor qilish uchun /cancel)"
    )
    await state.set_state(OrderStates.entering_pubg_id)
    await callback.answer()


@router.message(OrderStates.entering_pubg_id)
async def enter_pubg_id(message: Message, state: FSMContext):
    pubg_id = message.text.strip() if message.text else ""
    if not pubg_id.isdigit() or len(pubg_id) < 6:
        await message.answer(
            "⚠️ Noto'g'ri ID. Iltimos, faqat raqamlardan iborat PUBG Mobile ID yuboring."
        )
        return

    data = await state.update_data(pubg_id=pubg_id)
    package = data["package"]
    price_fmt = f"{package['price']:,}".replace(",", " ")

    await message.answer(
        "📦 <b>Buyurtma tafsilotlari</b>\n"
        f"🆔 PUBG ID: <code>{pubg_id}</code>\n"
        f"💎 UC: {package['amount']}\n"
        f"💰 Narx: {price_fmt} so'm\n\n"
        "💳 To'lovni quyidagi kartaga o'tkazing:\n"
        f"<code>{CARD_NUMBER}</code>\n"
        f"👤 {CARD_OWNER}\n\n"
        "To'lovni amalga oshirgach, chekning <b>screenshot</b>ini shu yerga yuboring 📸"
    )
    await state.set_state(OrderStates.waiting_payment)


@router.message(OrderStates.waiting_payment, F.photo)
async def receive_payment(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    package = data["package"]
    pubg_id = data["pubg_id"]

    order_id = db.add_order(
        user_id=message.from_user.id,
        username=message.from_user.username or message.from_user.first_name,
        pubg_id=pubg_id,
        uc_amount=package["amount"],
        price=package["price"],
    )

    await message.answer(
        "✅ Buyurtmangiz qabul qilindi!\n"
        "⏳ Admin to'lovni tekshirmoqda. Tasdiqlangach UC hisobingizga tushadi."
    )

    price_fmt = f"{package['price']:,}".replace(",", " ")
    caption = (
        f"🆕 <b>Yangi buyurtma #{order_id}</b>\n\n"
        f"👤 Foydalanuvchi: @{message.from_user.username or 'yoq'} (ID: <code>{message.from_user.id}</code>)\n"
        f"🆔 PUBG ID: <code>{pubg_id}</code>\n"
        f"💎 UC: {package['amount']}\n"
        f"💰 Narx: {price_fmt} so'm"
    )
    await bot.send_photo(
        chat_id=ADMIN_ID,
        photo=message.photo[-1].file_id,
        caption=caption,
        reply_markup=admin_order_kb(order_id),
    )
    await state.clear()


@router.message(OrderStates.waiting_payment)
async def wrong_payment_input(message: Message):
    await message.answer("📸 Iltimos, to'lov chekining rasmini (screenshot) yuboring.")

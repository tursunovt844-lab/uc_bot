from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

import database as db
from config import ADMIN_ID

router = Router()


def is_admin(user_id: int) -> bool:
    return user_id == ADMIN_ID


@router.callback_query(F.data.startswith("admin_confirm_"))
async def confirm_order(callback: CallbackQuery, bot: Bot):
    if not is_admin(callback.from_user.id):
        await callback.answer("Sizga ruxsat yo'q ❌", show_alert=True)
        return

    order_id = int(callback.data.split("_")[2])
    order = db.get_order(order_id)
    if not order:
        await callback.answer("Buyurtma topilmadi", show_alert=True)
        return
    if order[6] != "pending":
        await callback.answer("Bu buyurtma allaqachon ko'rib chiqilgan", show_alert=True)
        return

    db.update_status(order_id, "confirmed")
    user_id, uc_amount = order[1], order[4]

    await bot.send_message(
        user_id,
        f"✅ Buyurtmangiz tasdiqlandi!\n💎 {uc_amount} UC hisobingizga yuborildi.\n"
        "Xaridingiz uchun rahmat! 🎮",
    )
    await callback.message.edit_caption(
        caption=(callback.message.caption or "") + "\n\n✅ <b>TASDIQLANDI</b>"
    )
    await callback.answer("Tasdiqlandi ✅")


@router.callback_query(F.data.startswith("admin_reject_"))
async def reject_order(callback: CallbackQuery, bot: Bot):
    if not is_admin(callback.from_user.id):
        await callback.answer("Sizga ruxsat yo'q ❌", show_alert=True)
        return

    order_id = int(callback.data.split("_")[2])
    order = db.get_order(order_id)
    if not order:
        await callback.answer("Buyurtma topilmadi", show_alert=True)
        return
    if order[6] != "pending":
        await callback.answer("Bu buyurtma allaqachon ko'rib chiqilgan", show_alert=True)
        return

    db.update_status(order_id, "rejected")
    user_id = order[1]

    await bot.send_message(
        user_id, "❌ Kechirasiz, to'lovingiz tasdiqlanmadi. Admin bilan bog'laning."
    )
    await callback.message.edit_caption(
        caption=(callback.message.caption or "") + "\n\n❌ <b>RAD ETILDI</b>"
    )
    await callback.answer("Rad etildi ❌")


@router.message(Command("stats"))
async def stats(message: Message):
    if not is_admin(message.from_user.id):
        return
    count, total = db.get_stats()
    total = total or 0
    total_fmt = f"{total:,}".replace(",", " ")
    await message.answer(
        "📊 <b>Statistika</b>\n\n"
        f"✅ Tasdiqlangan buyurtmalar: {count}\n"
        f"💰 Umumiy tushum: {total_fmt} so'm"
    )

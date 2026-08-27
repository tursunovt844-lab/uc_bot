from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import UC_PACKAGES


def packages_kb():
    builder = InlineKeyboardBuilder()
    for pkg in UC_PACKAGES:
        price_fmt = f"{pkg['price']:,}".replace(",", " ")
        builder.button(
            text=f"💎 {pkg['amount']} UC — {price_fmt} so'm",
            callback_data=f"pkg_{pkg['id']}",
        )
    builder.adjust(1)
    return builder.as_markup()


def admin_order_kb(order_id: int):
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ To'landi", callback_data=f"admin_confirm_{order_id}")
    builder.button(text="❌ Rad etish", callback_data=f"admin_reject_{order_id}")
    builder.adjust(2)
    return builder.as_markup()

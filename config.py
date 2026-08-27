import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
CARD_NUMBER = os.getenv("CARD_NUMBER", "0000 0000 0000 0000")
CARD_OWNER = os.getenv("CARD_OWNER", "Ism Familiya")

# UC paketlari — kerak bo'lsa shu yerdan narxlarni/miqdorlarni o'zgartiring
UC_PACKAGES = [
    {"id": 1, "amount": 60, "price": 13000},
    {"id": 2, "amount": 325, "price": 65000},
    {"id": 3, "amount": 660, "price": 125000},
    {"id": 4, "amount": 1800, "price": 320000},
    {"id": 5, "amount": 3850, "price": 650000},
    {"id": 6, "amount": 8100, "price": 1300000},
]

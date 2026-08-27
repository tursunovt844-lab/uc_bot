from aiogram.fsm.state import State, StatesGroup


class OrderStates(StatesGroup):
    choosing_package = State()
    entering_pubg_id = State()
    waiting_payment = State()

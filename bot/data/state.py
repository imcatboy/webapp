from aiogram.fsm.state import State, StatesGroup


class CreateOrderState(StatesGroup):
    full_name = State()
    address = State()
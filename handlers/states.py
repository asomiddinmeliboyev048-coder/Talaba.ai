from aiogram.fsm.state import State, StatesGroup


class GenerationStates(StatesGroup):
    topic = State()
    subject = State()
    pages = State()
    language = State()
    output_format = State()

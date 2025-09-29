from aiogram.fsm.state import StatesGroup, State 

class  State_name (StatesGroup): 
    full_name = State()


class StateProduck (StatesGroup): 
    name = State()
    description = State()
    price = State ()
    quantity = State ()

class StateUpdateProduckt (StatesGroup) :
    name = State()
    description = State()
    price = State ()
    quantity = State ()

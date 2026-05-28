active_challenges = {}

def has_active_game(chat_id):
    return chat_id in active_challenges

def start_game(chat_id, game_type):
    active_challenges[chat_id] = game_type

def end_game(chat_id):
    if chat_id in active_challenges:
        del active_challenges[chat_id]

def get_game_type(chat_id):
    return active_challenges.get(chat_id)

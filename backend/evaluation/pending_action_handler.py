from backend.voice.session_state import session



def start_pending_action(action):

    session["pending_action"] = action
    session["awaiting_number"] = True


def clear_pending_action():

    session["pending_action"] = None
    session["awaiting_number"] = False
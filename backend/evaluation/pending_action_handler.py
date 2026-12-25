"""
pending_action_handler.py — Two-Step Voice Command State Helper
------------------------------------------------------------------------------
Purpose: Tracks when the assistant is waiting for the teacher to speak a
         follow-up number (for example, saying "give marks" first, then "3").

Used by:
  - `backend/voice/intent_engine.py`
  - `backend/voice/action_engine.py`
  - `backend/voice/local_voice_assistant.py`
  - `backend/services/voice_service.py`
"""

from backend.voice.session_state import session



def start_pending_action(action):
    """Remember `action` (e.g. 'give_marks') and flag that we expect a number next."""

    session["pending_action"] = action
    session["awaiting_number"] = True


def clear_pending_action():
    """Reset the waiting-for-number state after the follow-up command finishes or cancels."""

    session["pending_action"] = None
    session["awaiting_number"] = False
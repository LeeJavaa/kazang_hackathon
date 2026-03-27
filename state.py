STATES = ('red', 'purple', 'green')
MODES = ('solid', 'ring', 'flash')

current = {
    'state': 'green',
    'mode': 'solid',
    'show_middle_finger': False,
    'show_text': False,
}


def render_state():
    """Stub — teammates implement this to drive the LCD.
    Read from state.current to determine what to render.
    Call this after any state or config change.
    """
    pass

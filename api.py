import time
from microdot import Microdot, Response
import state

app = Microdot()
Response.default_content_type = 'application/json'


@app.get('/health')
async def health(request):
    return {'status': 'ok', 'uptime_ms': time.ticks_ms()}


@app.get('/state')
async def get_state(request):
    return dict(state.current)


@app.post('/state')
async def set_state(request):
    body = request.json
    if body is None:
        return {'error': 'JSON body required'}, 400

    new_state = body.get('state')
    if new_state is None:
        return {'error': 'state field required'}, 400
    if new_state not in state.STATES:
        return {'error': 'invalid state: must be one of ' + ', '.join(state.STATES)}, 400

    show_middle_finger = body.get('show_middle_finger')
    show_text = body.get('show_text')

    if new_state != 'red' and (show_middle_finger or show_text):
        return {'error': 'show_middle_finger and show_text are only valid for red state'}, 400

    state.current['state'] = new_state
    if show_middle_finger is not None:
        state.current['show_middle_finger'] = bool(show_middle_finger)
    if show_text is not None:
        state.current['show_text'] = bool(show_text)

    state.render_state()
    return dict(state.current)


@app.get('/config')
async def get_config(request):
    return {'mode': state.current['mode']}


@app.post('/config')
async def set_config(request):
    body = request.json
    if body is None:
        return {'error': 'JSON body required'}, 400

    mode = body.get('mode')
    if mode is None:
        return {'error': 'mode field required'}, 400
    if mode not in state.MODES:
        return {'error': 'invalid mode: must be one of ' + ', '.join(state.MODES)}, 400

    state.current['mode'] = mode
    state.render_state()
    return {'mode': state.current['mode']}


@app.errorhandler(404)
async def not_found(request, error):
    return {'error': 'not found'}, 404


@app.errorhandler(500)
async def internal_error(request, error):
    return {'error': 'internal error'}, 500

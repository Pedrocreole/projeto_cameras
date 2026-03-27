import secrets
from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit, join_room, leave_room
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(16)
# O async_mode='eventlet' é o melhor para streaming em tempo real
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

# Armazena os streams ativos: {stream_id: {sid: sid, viewers: set(), created_at: datetime}}
active_streams = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/camera')
def camera():
    return render_template('camera.html')

@app.route('/viewer')
def viewer():
    return render_template('viewer.html')

@socketio.on('register_broadcaster')
def handle_register_broadcaster(data):
    stream_id = secrets.token_hex(4).upper()
    active_streams[stream_id] = {
        'sid': request.sid,
        'viewers': set(),
        'created_at': datetime.now().isoformat()
    }
    join_room(stream_id)
    emit('registered', {'type': 'broadcaster', 'stream_id': stream_id})
    emit('new_stream', {'stream_id': stream_id}, broadcast=True)

@socketio.on('register_viewer')
def handle_register_viewer(data):
    stream_id = data.get('stream_id')
    if stream_id in active_streams:
        join_room(stream_id)
        active_streams[stream_id]['viewers'].add(request.sid)
        emit('registered', {'type': 'viewer', 'stream_id': stream_id})
        emit('viewer_count', {'count': len(active_streams[stream_id]['viewers'])}, to=active_streams[stream_id]['sid'])

@socketio.on('frame')
def handle_frame(data):
    stream_id = data.get('stream_id')
    if stream_id in active_streams:
        # Repassa o frame apenas para quem está assistindo esta câmera específica
        emit('frame', {'stream_id': stream_id, 'data': data.get('data')}, to=stream_id, include_self=False)

@socketio.on('disconnect')
def handle_disconnect():
    sid = request.sid
    for stream_id in list(active_streams.keys()):
        if active_streams[stream_id]['sid'] == sid:
            emit('stream_ended', {'stream_id': stream_id}, broadcast=True)
            del active_streams[stream_id]

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)

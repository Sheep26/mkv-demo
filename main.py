from flask import Flask, render_template, send_file, request, Response
import os
import subprocess
from time import time
import shutil
import atexit

def clear_hls():
    for item_name in os.listdir('hls'):
        item_path = os.path.join('hls', item_name)

        if os.path.isdir(item_path):
            shutil.rmtree(item_path)

if (not os.path.exists('media')):
    os.mkdir('media')

if (not os.path.exists('hls')):
    os.mkdir('hls')
else:
    clear_hls()

app = Flask(__name__)
media = os.listdir('media')

class Stream:
    def __init__(self, id):
        self.id = id
        self.last_used = time()

streams = []

@app.route('/api/get_media')
def get_media():
    return media

@app.route('/api/view_media')
def view_media():
    if (request.cookies.get('stream_id') == None):
        return Response(status=400)

    found = False

    for stream in streams:
        if stream.id == int(request.cookies.get('stream_id')):
            found = True
    
    if (not found):
        return Response(status=400)

    stream = streams[int(request.cookies.get('stream_id'))]
    stream.last_used = time()

    return send_file(f"hls/{request.cookies.get('stream_id')}/index.m3u8")

@app.route('/api/get_segment/<segment>')
def get_segment(segment):
    if (request.cookies.get('stream_id') == None):
        return Response(status=400)

    found = False

    for stream in streams:
        if stream.id == int(request.cookies.get('stream_id')):
            found = True
    
    if (not found):
        return Response(status=400)

    stream = streams[int(request.cookies.get('stream_id'))]
    stream.last_used = time()

    return send_file(f"hls/{request.cookies.get('stream_id')}/{segment}")

@app.route('/watch')
def watch():
    stream = Stream(len(streams))
    streams.append(stream)

    response = Response(render_template('watch.html'))
    response.set_cookie('stream_id', str(stream.id))
    command = [
        'ffmpeg',
        '-i', f"media/{media[int(request.args['media'])]}",
        '-c:v', 'copy',
        '-c:a', 'aac',
        '-ac', '2',
        '-sn',
        '-f', 'hls',
        '-hls_time', '6',
        '-hls_list_size', '0',
        '-hls_base_url', '/api/get_segment/'
        '', f'hls/{stream.id}/index.m3u8'
    ]

    os.makedirs(f'hls/{stream.id}', exist_ok=True)
    subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    return response

@app.route('/')
def index():
    return render_template('index.html')

atexit.register(clear_hls)

if __name__ == '__main__':
    app.run('0.0.0.0', 8080)
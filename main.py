from flask import Flask, render_template, send_file, request, Response
import os
import subprocess
from time import time, sleep
import shutil
import atexit
import threading
from random import randint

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
        self.ffmpeg: subprocess.Popen = None

streams = []

def get_stream(id) -> Stream:
    try:
        for stream in streams:
            if stream.id == int(id):
                return stream
    except TypeError:
        print('TypeError')
        return None

    print('No matches')
    return None

@app.route('/api/get_media')
def get_media():
    return media

@app.route('/api/view_media')
def view_media():
    stream = get_stream(request.cookies.get('stream_id'))

    if not stream:
        return Response(status=400)

    stream.last_used = time()
    file_path = os.path.join('hls', str(stream.id), 'index.m3u8')

    if os.path.exists(file_path):
        return send_file(file_path)

    return Response(status=404)

@app.route('/api/get_segment/<segment>')
def get_segment(segment):
    stream = get_stream(request.cookies.get('stream_id'))

    if not stream:
        return Response(status=400)

    stream.last_used = time()
    file_path = os.path.join('hls', str(stream.id), segment)

    if os.path.exists(file_path):
        return send_file(file_path)

    return Response(status=404)

@app.route('/watch')
def watch():
    stream = Stream(randint(0,2**24))
    streams.append(stream)

    response = Response(render_template('watch.html'))
    response.set_cookie('stream_id', str(stream.id))
    os.makedirs(f'hls/{stream.id}', exist_ok=True)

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
    stream.ffmpeg = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return response

@app.route('/')
def index():
    return render_template('index.html')

def clear_stream(stream: Stream):
    if stream.ffmpeg.poll() is None:
        stream.ffmpeg.terminate()

        try:
            exit_code = stream.ffmpeg.wait(timeout=5)
            print(f"Process closed with exit code: {exit_code}")
        except subprocess.TimeoutExpired:
            # 3. Force kill if it hangs
            print("Process did not terminate, forcing kill...")
            stream.ffmpeg.kill()
            stream.ffmpeg.wait()

    shutil.rmtree(f"hls/{stream.id}")
    streams.remove(stream)

def clear_unused_streams():
    # Clear streams that haven't been used in the past 5 minutes, every minute.
    while True:
        for stream in streams:
            if time() - stream.last_used > 300:
                clear_stream(stream)

        sleep(60)

#atexit.register(clear_hls)

if __name__ == '__main__':
    clear_unused_streams_thread = threading.Thread(target=clear_unused_streams, daemon=True)
    clear_unused_streams_thread.start()

    app.run('0.0.0.0', 8080)
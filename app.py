from flask import Flask, render_template, request, Response, jsonify, send_file
import threading
import queue
import json
import uuid
import os
from scraper import jalankan_scraper

app = Flask(__name__)
scrape_sessions = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/scrape', methods=['POST'])
def scrape():
    data = request.get_json()
    keyword = data.get('keyword', '').strip()
    lokasi = data.get('lokasi', '').strip()
    max_results = min(int(data.get('max_results', 10)), 50)

    if not keyword or not lokasi:
        return jsonify({'error': 'Keyword dan lokasi wajib diisi'}), 400

    session_id = str(uuid.uuid4())
    q = queue.Queue()
    scrape_sessions[session_id] = q

    def run():
        def cb(msg, detail=None):
            q.put({'msg': msg, 'data': detail})
        jalankan_scraper(keyword, lokasi, max_results, cb)
        scrape_sessions.pop(session_id, None)

    threading.Thread(target=run, daemon=True).start()
    return jsonify({'session_id': session_id})

@app.route('/progress/<session_id>')
def progress(session_id):
    def generate():
        q = scrape_sessions.get(session_id)
        if not q:
            yield f"data: {json.dumps({'msg': 'ERROR: Session tidak ditemukan'})}\n\n"
            return
        while True:
            try:
                item = q.get(timeout=180)
                yield f"data: {json.dumps(item)}\n\n"
                if item['msg'].startswith('SELESAI:') or item['msg'].startswith('ERROR:'):
                    break
            except queue.Empty:
                yield f"data: {json.dumps({'msg': 'ERROR: Timeout'})}\n\n"
                break

    return Response(generate(), mimetype='text/event-stream', headers={
        'Cache-Control': 'no-cache',
        'X-Accel-Buffering': 'no',
    })

@app.route('/download/<path:filename>')
def download(filename):
    # Cegah path traversal
    filename = os.path.basename(filename)
    filepath = os.path.join(os.getcwd(), filename)
    if not os.path.exists(filepath):
        return 'File tidak ditemukan', 404
    return send_file(filepath, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True, port=5000)

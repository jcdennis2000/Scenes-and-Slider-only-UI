
from flask import Flask, render_template, jsonify, request
import os
import json
import uuid

app = Flask(__name__)
SCENES_FILE = "scenes.json"

def read_scenes():
    if not os.path.exists(SCENES_FILE):
        return []
    try:
        with open(SCENES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def write_scenes(scenes):
    with open(SCENES_FILE, "w", encoding="utf-8") as f:
        json.dump(scenes, f, indent=2)

@app.route('/')
def index():
    scenes = read_scenes()
    return render_template('index.html', scenes=scenes)

@app.route('/api/scenes', methods=['GET'])
def api_list_scenes():
    return jsonify(read_scenes())

@app.route('/api/scenes', methods=['POST'])
def api_save_scene():
    payload = request.json or {}
    name = (payload.get('name') or '').strip()
    values = payload.get('values')
    scene_id = payload.get('id')

    if not name:
        return jsonify({'status': 'error', 'message': 'Name required'}), 400
    if not isinstance(values, list) or len(values) != 3:
        return jsonify({'status': 'error', 'message': 'Three values required'}), 400

    scenes = read_scenes()

    if scene_id:
        for s in scenes:
            if s.get('id') == scene_id:
                s['name'] = name
                s['values'] = values
                write_scenes(scenes)
                return jsonify({'status': 'ok', 'scene': s})

    new_scene = {
        'id': str(uuid.uuid4()),
        'name': name,
        'values': values
    }
    scenes.append(new_scene)
    write_scenes(scenes)
    return jsonify({'status': 'ok', 'scene': new_scene})

@app.route('/api/scenes/<scene_id>', methods=['DELETE'])
def api_delete_scene(scene_id):
    scenes = read_scenes()
    new_scenes = [s for s in scenes if s.get('id') != scene_id]
    if len(new_scenes) == len(scenes):
        return jsonify({'status': 'error', 'message': 'Scene not found'}), 404
    write_scenes(new_scenes)
    return jsonify({'status': 'ok'})

@app.route('/api/live_update', methods=['POST'])
def api_live_update():
    data = request.json or {}
    values = data.get('values', [])
    if not isinstance(values, list) or len(values) != 3:
        return jsonify({'status': 'error', 'message': 'Expected 3 values'}), 400

    # ⚙️ SERIAL COMMUNICATION WOULD GO HERE
    print(f"[LIVE UPDATE] Slider values: {values}")
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

from flask import Flask, request, jsonify, render_template
import os
from services.data_loader import load_rainfall_data
from services.qa_engine import get_answer

app = Flask(__name__, static_folder='static', template_folder='templates')


# Resolve dataset path: try a few common names/locations to be robust during development
def _find_data_path():
    base = os.path.dirname(__file__)
    candidates = [
        os.path.join(base, 'data', 'rainfall_2019_district.csv'),
        os.path.join(base, 'data', 'rainfall_by_districts_2019.csv'),
        os.path.join(base, '..', 'rainfall_by_districts_2019.csv'),
        os.path.join(base, '..', 'rainfall_2019_district.csv'),
        os.path.join(base, 'data', 'rainfall.csv'),
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    # last resort: raise with hint
    raise FileNotFoundError(
        'Could not find rainfall CSV. Looked for: ' + ', '.join(candidates)
    )


# Load rainfall data on startup
DATA_PATH = _find_data_path()
rainfall_df, meta = load_rainfall_data(DATA_PATH)


@app.route('/')
def index():
    # Informational landing page with project description and features
    return render_template('home.html')


@app.route('/chat')
def chat():
    # Chat UI (existing index.html contains chat interface)
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask():
    payload = request.get_json(silent=True) or {}
    # Accept both keys for compatibility
    user_question = (payload.get('question') or payload.get('message') or '').strip()
    if not user_question:
        return jsonify({'answer': 'Please type a question.'}), 400

    answer, chart = get_answer(user_question, rainfall_df, meta)
    return jsonify({'answer': answer, 'chart': chart})

if __name__ == '__main__':
    app.run(debug=True)
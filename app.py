"""
app.py
Aplikasi Flask untuk proyek UAS Teori Bahasa dan Otomata.
Studi kasus: Implementasi DFA untuk Validasi Digit Kontrol Nomor ISBN-13
             Buku, menggunakan dataset buku dari Kaggle.
"""

import json
import os

from flask import Flask, jsonify, render_template, request

from dfa import result_to_dict, run_dfa

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAMPLES_PATH = os.path.join(BASE_DIR, "data", "sample_isbn.json")

app = Flask(__name__)


def load_samples():
    with open(SAMPLES_PATH, encoding="utf-8") as f:
        return json.load(f)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/samples")
def api_samples():
    return jsonify(load_samples())


@app.route("/api/validate", methods=["POST"])
def api_validate():
    payload = request.get_json(silent=True) or {}
    isbn = str(payload.get("isbn", ""))
    result = run_dfa(isbn)
    return jsonify(result_to_dict(result))


@app.errorhandler(404)
def not_found(_e):
    return jsonify({"error": "Halaman tidak ditemukan"}), 404


if __name__ == "__main__":
    # Untuk pengembangan lokal saja. Saat deploy produksi, gunakan
    # WSGI server seperti gunicorn (lihat README.md).
    app.run(debug=True, host="0.0.0.0", port=5000)

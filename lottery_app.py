
import os
import json
from flask import Flask, request, jsonify, send_file
from datetime import datetime

app = Flask(__name__)
DATA_DIR = "data"
API_KEY = "mysecretkey123"

def validate_key():
    return request.args.get("key") == API_KEY

def load_json(path):
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

@app.route("/predictions_data")
def predictions_data():
    if not validate_key(): return jsonify({"error": "Unauthorized"}), 403
    game = request.args.get("game", "NY win4").replace(" ", "_")
    path = os.path.join(DATA_DIR, f"{game}_predictions.json")
    return jsonify(load_json(path))

@app.route("/weekly_report_data")
def weekly_report_data():
    if not validate_key(): return jsonify({"error": "Unauthorized"}), 403
    return jsonify(load_json(os.path.join(DATA_DIR, "weekly_report.json")))

@app.route("/view_predictions")
def view_predictions():
    if not validate_key(): return jsonify({"error": "Unauthorized"}), 403
    date = request.args.get("date")
    path = os.path.join(DATA_DIR, "archive", f"{date}_predictions.json")
    return jsonify(load_json(path))

@app.route("/backtest_data")
def backtest_data():
    if not validate_key(): return jsonify({"error": "Unauthorized"}), 403
    data = load_json(os.path.join(DATA_DIR, "backtest.json"))
    return jsonify(data)

@app.route("/weekly_report_for_week")
def weekly_report_for_week():
    if not validate_key(): return jsonify({"error": "Unauthorized"}), 403
    date = request.args.get("start_date")
    path = os.path.join(DATA_DIR, "historical_reports", f"{date}.json")
    return jsonify(load_json(path))

@app.route("/list_games")
def list_games():
    if not validate_key(): return jsonify({"error": "Unauthorized"}), 403
    files = os.listdir(DATA_DIR)
    games = [f.replace("_predictions.json", "").replace("_", " ") for f in files if f.endswith("_predictions.json")]
    return jsonify(sorted(games))

@app.route("/list_archive_dates")
def list_archive_dates():
    if not validate_key(): return jsonify({"error": "Unauthorized"}), 403
    path = os.path.join(DATA_DIR, "archive")
    if not os.path.exists(path):
        return jsonify([])
    files = [f.replace("_predictions.json", "") for f in os.listdir(path) if f.endswith("_predictions.json")]
    return jsonify(sorted(files))

@app.route("/glide_predictions")
def glide_predictions():
    if not validate_key(): return jsonify({"error": "Unauthorized"}), 403
    game = request.args.get("game", "NY win4").replace(" ", "_")
    data = load_json(os.path.join(DATA_DIR, f"{game}_predictions.json"))
    flat = []
    for g in data:
        for p in g["predictions"]:
            flat.append({
                "game": g["game"],
                "hot": g["hot_number"],
                "mirror": g["mirror_number"],
                "accuracy": g["model_accuracy"],
                "combo": p["combo"],
                "score": p["final_score"]
            })
    return jsonify(flat)

@app.route("/glide_weekly_report")
def glide_weekly_report():
    if not validate_key(): return jsonify({"error": "Unauthorized"}), 403
    data = load_json(os.path.join(DATA_DIR, "weekly_report.json"))
    return jsonify(data.get("report_data", []))

@app.route("/glide_view_predictions")
def glide_view_predictions():
    if not validate_key(): return jsonify({"error": "Unauthorized"}), 403
    date = request.args.get("date")
    return jsonify(load_json(os.path.join(DATA_DIR, "archive", f"{date}_predictions.json")))

@app.route("/glide_backtest")
def glide_backtest():
    if not validate_key(): return jsonify({"error": "Unauthorized"}), 403
    data = load_json(os.path.join(DATA_DIR, "backtest.json"))
    return jsonify(data.get("hit_data", []))

@app.route("/glide_weekly_report_for_week")
def glide_weekly_report_for_week():
    if not validate_key(): return jsonify({"error": "Unauthorized"}), 403
    date = request.args.get("start_date")
    data = load_json(os.path.join(DATA_DIR, "historical_reports", f"{date}.json"))
    return jsonify(data.get("report_data", []))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)

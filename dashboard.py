from flask import Flask, jsonify, render_template
import json, os

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/data")
def data():
    if not os.path.exists("data.json"):
        return jsonify({"slots": {}, "vehicle_time": {}})
    with open("data.json", "r") as f:
        return jsonify(json.load(f))

if __name__ == "__main__":
    app.run(debug=False, port=5000)
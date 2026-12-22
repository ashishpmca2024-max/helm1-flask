
import os
from flask import Flask, jsonify

app = Flask(__name__)

APP_VERSION = os.getenv("APP_VERSION", "v1")
APP_MESSAGE = os.getenv(
    "APP_MESSAGE",
    "Hello from Flask + Kubernetes + Argo CD"
)


@app.route("/")
def home():
    return jsonify({
        "application": "flask",
        "message": APP_MESSAGE,
        "version": APP_VERSION
    })


@app.route("/health")
def health():
    return jsonify({"status": "healthy"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

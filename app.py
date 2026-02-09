"""
Flask API для кейса VPe04 — Автодеплой бота.
Эндпоинты: /, /health, /info, /multiply, /divide
"""
import os
import platform
import sys
from datetime import datetime
from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/")
def index():
    """Корневой эндпоинт с информацией об окружении."""
    return jsonify({
        "message": "AutoDeploy Flask API",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "pythonversion": sys.version.split()[0],
        "platform": platform.platform(),
        "containerid": os.environ.get("HOSTNAME", "unknown"),
        "environment": dict(os.environ),
    })


@app.route("/health")
def health():
    """Проверка работоспособности сервиса."""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat() + "Z",
    })


@app.route("/info")
def info():
    """Детальная информация о системе."""
    return jsonify({
        "pythonversion": sys.version.split()[0],
        "platform": platform.platform(),
        "architecture": platform.machine(),
        "processor": platform.processor(),
        "hostname": platform.node(),
        "workingdirectory": os.getcwd(),
        "user": os.environ.get("USER", os.environ.get("USERNAME", "unknown")),
    })


@app.route("/multiply/<int:a>/<int:b>")
def multiply(a: int, b: int):
    """Умножение двух чисел."""
    return jsonify({"result": a * b})


@app.route("/divide/<int:a>/<int:b>")
def divide(a: int, b: int):
    """Деление двух чисел. При b=0 возвращает 400."""
    if b == 0:
        return jsonify({"error": "Division by zero"}), 400
    return jsonify({"result": a / b})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)

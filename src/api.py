import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, jsonify, request
from utils import setup_logging
from analytics import (
    list_kpi_names, 
    list_technologies,
    list_circles,
    suggest_kpi_names,
    query_kpi,
)
from config import API_HOST, API_PORT

logger = setup_logging()

app = Flask(__name__)

# Routes

@app.get("/kpis")
def get_kpis():
    logger.info("GET /kpis")
    return jsonify({"kpis": list_kpi_names(), "count": len(list_kpi_names())})


@app.get("/kpi")
def get_kpi():
    name   = request.args.get("name", "").strip()
    tech   = request.args.get("tech", "").strip()
    circle = request.args.get("circle", "").strip()

    logger.info("GET /kpi — name='%s', tech='%s', circle='%s'", name, tech, circle)

    if not name or not tech or not circle:
        return jsonify({
            "status": "error",
            "message": "Missing required parameters: name, tech, circle",
        }), 400

    result = query_kpi(name, tech, circle)

    if result["status"] == "error":
        return jsonify(result), 404

    return jsonify(result)


@app.get("/kpis/suggest")
def suggest():
    partial = request.args.get("q", "").strip()
    logger.info("GET /kpis/suggest — q='%s'", partial)

    if not partial:
        return jsonify({"status": "error", "message": "Missing query param 'q'"}), 400

    suggestions = suggest_kpi_names(partial)
    return jsonify({"query": partial, "suggestions": suggestions})


@app.get("/technologies")
def get_technologies():
    return jsonify({"technologies": list_technologies()})


@app.get("/circles")
def get_circles():
    return jsonify({"circles": list_circles()})


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "kpi-analytics-api"})

# Entry-point
if __name__ == "__main__":
    logger.info("Starting Flask API on %s:%s", API_HOST, API_PORT)
    app.run(host=API_HOST, port=API_PORT, debug=False)

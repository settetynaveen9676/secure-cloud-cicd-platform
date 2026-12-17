from flask import Flask, jsonify, request
from bson import ObjectId
from datetime import datetime, timezone
from pymongo.errors import PyMongoError

from app.database import incidents, check_connection
from app.security import token_required

app = Flask(__name__)

@app.get("/")
def home():
    return jsonify({
        "project": "Secure Cloud CI/CD Platform",
        "status": "running",
        "version": "1.0.0"
    })

@app.get("/health")
def health():
    try:
        check_connection()
        return jsonify({
            "status": "healthy",
            "database": "connected"
        }), 200
    except PyMongoError:
        return jsonify({"status": "unhealthy"}), 503

@app.post("/incidents")
@token_required
def create_incident():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400

    title = data.get("title")
    severity = data.get("severity", "medium")

    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "Title required"}), 400

    if severity not in ["low", "medium", "high", "critical"]:
        return jsonify({"error": "Invalid severity"}), 400

    incident = {
        "title": title.strip(),
        "severity": severity,
        "status": "open",
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    result = incidents.insert_one(incident)

    return jsonify({
        "message": "Incident created",
        "id": str(result.inserted_id)
    }), 201

@app.get("/incidents")
@token_required
def get_incidents():
    results = []

    for incident in incidents.find().limit(100):
        incident["_id"] = str(incident["_id"])
        results.append(incident)

    return jsonify(results), 200

@app.put("/incidents/<incident_id>")
@token_required
def update_incident(incident_id):
    if not ObjectId.is_valid(incident_id):
        return jsonify({"error": "Invalid ID"}), 400

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400

    status = data.get("status")

    if status not in ["open", "in_progress", "resolved"]:
        return jsonify({"error": "Invalid status"}), 400

    result = incidents.update_one(
        {"_id": ObjectId(incident_id)},
        {"$set": {"status": status}}
    )

    if result.matched_count == 0:
        return jsonify({"error": "Incident not found"}), 404

    return jsonify({"message": "Incident updated"})

@app.delete("/incidents/<incident_id>")
@token_required
def delete_incident(incident_id):
    if not ObjectId.is_valid(incident_id):
        return jsonify({"error": "Invalid ID"}), 400

    result = incidents.delete_one({
        "_id": ObjectId(incident_id)
    })

    if result.deleted_count == 0:
        return jsonify({"error": "Incident not found"}), 404

    return jsonify({"message": "Incident deleted"})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)

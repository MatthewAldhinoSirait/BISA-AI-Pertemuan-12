# app.py
from flask import Flask, request, jsonify
import mysql.connector
import joblib
import numpy as np

# ========== Load Model ==========
model = joblib.load("logistic_regression_model.pkl")

# ========== Setup Flask ==========
app = Flask(__name__)

# ========== Database Connection ==========
def get_db_connection():
    conn = mysql.connector.connect(
        host="localhost",       # sesuaikan
        user="root",            # sesuaikan
        password="",            # sesuaikan
        database="bisaai"       # dari patients.sql
    )
    return conn

# ========== Feature Order ==========
FEATURES = [
    "pregnancies", "glucose", "bloodpressure",
    "skinthickness", "insulin", "bmi",
    "diabetespedigreefunction", "age"
]

# ========== Inference from DB ==========
@app.route("/predict/id/<int:patient_id>", methods=["GET"])
def predict_from_id(patient_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM patients WHERE id = %s", (patient_id,))
    patient = cursor.fetchone()
    cursor.close()
    conn.close()

    if not patient:
        return jsonify({"error": "Patient not found"}), 404

    X = np.array([[patient[f] for f in FEATURES]])
    prediction = model.predict(X)[0]
    probability = model.predict_proba(X)[0, 1]

    return jsonify({
        "id": patient_id,
        "features": {f: patient[f] for f in FEATURES},
        "prediction": int(prediction),
        "probability": float(probability)
    })

# ========== Inference from Manual Input ==========
@app.route("/predict/manual", methods=["POST"])
def predict_manual():
    data = request.json
    try:
        X = np.array([[data[f] for f in FEATURES]])
    except KeyError as e:
        return jsonify({"error": f"Missing feature: {str(e)}"}), 400

    prediction = model.predict(X)[0]
    probability = model.predict_proba(X)[0, 1]

    return jsonify({
        "input": data,
        "prediction": int(prediction),
        "probability": float(probability)
    })

# ========== Run Server ==========
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=6789, debug=True)
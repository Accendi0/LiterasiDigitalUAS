from getpass import getpass

import mysql.connector
from flask import Flask, jsonify

app = Flask(__name__)
from pathlib import Path
import joblib
import pandas as pd

lokasi_model = Path(__file__).parent / "models" / "agrisense_klasifikasi_siram.joblib"
paket_siram = joblib.load(lokasi_model)
model_siram = paket_siram["model"]
fitur_siram = paket_siram["fitur"]

@app.get("/api/sensor/latest")
def sensor_terbaru():
    with mysql.connector.connect(**app.config["MYSQL"]) as db:
        with db.cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT id, received_at_utc, temperature_c, air_humidity_pct,
                       soil_moisture_pct, light_intensity, pump_status, mode
                FROM sensor_readings
                ORDER BY received_at_utc DESC, id DESC
                LIMIT 1
            """)
            data = cursor.fetchone()

    if data is None:
        return jsonify({"pesan": "Belum ada data sensor"}), 404

    data["received_at_utc"] = data["received_at_utc"].isoformat() + "Z"
    for kolom in ("temperature_c", "air_humidity_pct", "soil_moisture_pct"):
        data[kolom] = float(data[kolom])

        nilai_sensor = {nama: float(data[nama]) for nama in fitur_siram}
    input_model = pd.DataFrame([nilai_sensor], columns=fitur_siram)
    label = model_siram.predict(input_model)[0]
    data["rekomendasi"] = str(label)

    return jsonify(data)

@app.get("/")
def dashboard():
    return app.send_static_file("dashboard.html")

if __name__ == "__main__":
    app.config["MYSQL"] = {
        "host": "127.0.0.1",
        "port": 3306,
        "user": input("Username MySQL [root]: ").strip() or "root",
        "password": getpass("Password MySQL: "),
        "database": "agrisense_ai",
    }
    app.run(host="127.0.0.1", port=5000)
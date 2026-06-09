from flask import Flask, render_template, request, jsonify
import paho.mqtt.client as mqtt
import json

app = Flask(__name__, template_folder='../templates', static_folder='../static')

# === KONFIGURASI MQTT KAMU ===
MQTT_BROKER = "195.35.23.135"
MQTT_PORT = 1883
MQTT_USER = "/vh-iot-cps-2026:iot-cps-2026"
MQTT_PASS = "iotcihuy71."
MQTT_TOPIC = "routing_ac_analytical"

@app.route('/')
def index():
    return render_template('index.html')

# Endpoint untuk menerima perintah dari tombol web
@app.route('/kirim-perintah', methods=['POST'])
def kirim_perintah():
    try:
        data = request.json # Mengambil data tombol dari frontend
        
        # Kirim data ke broker MQTT kamu
        mqtt_client = mqtt.Client()
        mqtt_client.username_pw_set(MQTT_USER, MQTT_PASS)
        mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
        mqtt_client.publish(MQTT_TOPIC, json.dumps(data))
        mqtt_client.disconnect()
        
        return jsonify({"status": "sukses", "pesan": "Perintah terkirim ke MQTT"}), 200
    except Exception as e:
        return jsonify({"status": "gagal", "error": str(e)}), 500

# Baris wajib agar Flask bisa berjalan di Serverless Vercel
def handler(request, start_response):
    return app(request, start_response)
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

# Variabel global untuk menyimpan data sensor terakhir
data_sensor_terakhir = {
    "temperature": "--",
    "humidity": "--"
}

# Callback saat berhasil terhubung ke MQTT Broker
def on_connect(client, userdata, flags, rc):
    print(f"Python terhubung ke MQTT dengan kode: {rc}")
    client.subscribe(MQTT_TOPIC)

# Callback saat menerima pesan dari ESP8266
def on_message(client, userdata, msg):
    global data_sensor_terakhir
    try:
        payload = msg.payload.decode()
        data = json.loads(payload)
        # Jika data berisi temperatur, simpan di memori server
        if "temperature" in data:
            data_sensor_terakhir["temperature"] = data["temperature"]
            data_sensor_terakhir["humidity"] = data["humidity"]
            print("Data sensor diperbarui di backend:", data_sensor_terakhir)
    except Exception as e:
        pass

# Jalankan MQTT Client di latar belakang serverless (On-demand)
try:
    mqtt_client = mqtt.Client()
    mqtt_client.username_pw_set(MQTT_USER, MQTT_PASS)
    mqtt_client.on_connect = on_connect
    mqtt_client.on_message = on_message
    mqtt_client.connect_async(MQTT_BROKER, MQTT_PORT, 60)
    mqtt_client.loop_start()
except Exception as e:
    print("Gagal inisialisasi MQTT:", e)

@app.route('/')
def index():
    return render_template('index.html')

# ENDPOINT BARU: Tempat HTML mengambil data sensor secara aman
@app.route('/ambil-data', methods=['GET'])
def ambil_data():
    return jsonify(data_sensor_terakhir), 200

# Endpoint untuk menerima perintah dari tombol web
@app.route('/kirim-perintah', methods=['POST'])
def kirim_perintah():
    try:
        data = request.json
        
        client_kirim = mqtt.Client()
        client_kirim.username_pw_set(MQTT_USER, MQTT_PASS)
        client_kirim.connect(MQTT_BROKER, MQTT_PORT, 60)
        client_kirim.publish(MQTT_TOPIC, json.dumps(data))
        client_kirim.disconnect()
        
        return jsonify({"status": "sukses", "pesan": "Perintah terkirim ke MQTT"}), 200
    except Exception as e:
        return jsonify({"status": "gagal", "error": str(e)}), 500

def handler(request, start_response):
    return app(request, start_response)
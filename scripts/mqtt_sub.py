# -*- coding: utf-8 -*-
import paho.mqtt.client as mqtt
import time
import json
from logger import *
from datetime import datetime
import os

# Mapa de unidades
UNITS = {
    "runtime": "s",
    "voltage": "V", 
    "current": "A",
    "activePower": "W",
    "reactivePower": "var",
    "apparentPower": "VA",
    "powerFactor": "cos_phi",
    "frequency": "Hz",
    "activeEnergy": "Wh"
}

# Arquivo de log
CSV_FILE = "logger.csv"
log = Logger(CSV_FILE)

# Cria cabeçalho se o arquivo não existir ou estiver vazio
if not os.path.exists(CSV_FILE) or os.stat(CSV_FILE).st_size == 0:
    with open(CSV_FILE, "w", encoding="utf-8") as f:
        f.write("Id;Datasource;Sensor;Value;Unit;Date;Description;Label\n")

def on_connect(client, userdata, flags, reason_code, properties):
    print(f"Connected with result code {reason_code}")
    client.subscribe("energy/data")
    userdata["global_id"] = 0

def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode("utf-8")
        data = json.loads(payload)
        print(f"Dados recebidos: {data}")
    except Exception as e:
        print("Erro ao decodificar JSON:", e)
        return

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for sensor, value in data.items():
        userdata["global_id"] += 1
        unit = UNITS.get(sensor, "")
        line = f"{userdata['global_id']};OPTA;{sensor};{value};{unit};{timestamp};{sensor};{sensor}\n"
        log.write(line)

    print(f"Dados gravados no CSV ({len(data)} entradas).")

def on_publish(client, userdata, mid, reason_code, properties):
    pass

mqttc = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, userdata={})
mqttc.on_connect = on_connect
mqttc.on_message = on_message
mqttc.on_publish = on_publish

mqttc.connect("broker.hivemq.com", 1883, 60)
mqttc.loop_forever()
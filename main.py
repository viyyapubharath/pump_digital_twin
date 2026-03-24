import paho.mqtt.client as mqtt
import json
import pandas as pd

import analysis
import monitoring
import visualization

history = []
df = pd.DataFrame(columns=["Temperature", "Pressure", "Vibration"])

def on_message(client, userdata, message):
    global df

    data = json.loads(message.payload.decode())

    history.append(data)
    df = pd.DataFrame(history)

    print("\n--- Digital Twin ---")
    print("Health:", analysis.Pump_health(df))
    print("Alerts:", monitoring.alerts(df))

    visualization.four_graph(df)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
client.on_message = on_message

client.connect("broker.hivemq.com", 1883)

client.subscribe("project/machine/data")


print("Digital Twin Running...")
client.loop_forever()

import paho.mqtt.client as mqtt
import json
import time
from DGL import simulation_steps

Time_val = time.time() # assign a basic values
Temperature = 70
Pressure = 10
Vibration = 0.2

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)# create a client 
client.connect("broker.hivemq.com", 1883)

while True:
    Time_val, Temperature, Pressure, Vibration = simulation_steps(
        Time_val, Temperature, Pressure, Vibration
    )

    data = {
        "Time": Time_val,
        "Temperature": Temperature,
        "Pressure": Pressure,
        "Vibration": Vibration
    }

    message = json.dumps(data) # dumped or converted into the json

    client.publish("project/machine/data", message)

    print("Sent:", data)

    time.sleep(2)

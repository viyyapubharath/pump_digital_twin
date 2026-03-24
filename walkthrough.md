# Walkthrough - Digital Twin Project Fixes

I have resolved the issues with the Digital Twin project, including the missing `pandas` library and UI bugs in the Streamlit dashboard.

## Changes Made

### 🛠 Dependency Resolution
- Installed `pandas`, `streamlit`, and `paho-mqtt` using `pip`.
- Verified that all imports work correctly in the current Python environment.

### 🎨 UI Improvements
- **Graph Titles**: Added descriptive headers above each chart (`Temperature`, `Pressure`, `Vibration`, `Trend`) since the current Streamlit version doesn't support the `title` argument directly in `st.line_chart`.
- **Alerts Display**: Refactored the alert section to split multiple alerts into individual error boxes for better visibility.
- **Metric Formatting**: Ensured that the metrics for Temperature, Vibration, and Pressure are displayed with 2 decimal places.

### 🔌 Live Data Verification
- Started the [publisher.py](file:///c:/Users/LENOVO/Downloads/digital_twin_project/publisher.py) script to simulate real-time sensor data over MQTT.
- Verified that the Streamlit application ([app.py](file:///c:/Users/LENOVO/Downloads/digital_twin_project/app.py)) correctly receives and visualizes this data.

## Verification Results

### 📡 Data Flow
The publisher is successfully sending simulated data to the HiveMQ broker:
```text
Sent: {'Time': 1774367700.769, 'Temperature': 69.83, 'Pressure': 10.04, 'Vibration': 0.18}
```

### 📊 Dashboard
The dashboard is running locally and reflecting live updates.

> [!NOTE]
> Since `git` is not currently installed on your system, I couldn't initialize a repository. To add this to GitHub, you will need to install Git and create an account manually. I can provide instructions for this if needed!

@```diff:app.py
import streamlit as st
import pandas as pd
import paho.mqtt.client as mqtt
import json
import time
import analysis
import monitoring

# ---------------- UI CONFIG ----------------
st.set_page_config(page_title="Digital Twin Dashboard", layout="wide")

st.title("🏭 Digital Twin - Pump Monitoring System")

# ---------------- SESSION STORAGE ----------------
if "history" not in st.session_state:
    st.session_state.history = []

# ---------------- MQTT SET UP ----------------
if "mqtt_client" not in st.session_state:
    # ---------------- MQTT CALLBACK ----------------
    def on_message(client, userdata, message):
        try:
            data = json.loads(message.payload.decode())
            st.session_state.history.append(data)
            # Keep history to max 100 points
            if len(st.session_state.history) > 100:
                st.session_state.history.pop(0)
        except Exception as e:
            print("Error in callback:", e)

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
    client.on_message = on_message
    try:
        client.connect("broker.hivemq.com", 1883)
        client.subscribe("project/machine/data")
        st.session_state.mqtt_client = client
    except Exception as e:
        st.error(f"MQTT connection failed: {e}")

# Process network traffic manually in the main thread
if "mqtt_client" in st.session_state:
    st.session_state.mqtt_client.loop(timeout=0.1)

# ---------------- DASHBOARD ----------------
if len(st.session_state.history) > 0:

    df = pd.DataFrame(st.session_state.history)
    if "Time" in df.columns:
        df["Time"] = pd.to_datetime(df["Time"], unit="s")
    latest = df.iloc[-1]

    # -------- METRICS --------
    col1, col2, col3 = st.columns(3)

    col1.metric("🌡 Temperature", f"{latest['Temperature']} °C")
    col2.metric("⚙ Vibration", f"{latest['Vibration']}")
    col3.metric("💧 Pressure", f"{latest['Pressure']}")

    # -------- HEALTH --------
    st.subheader("📊 Machine Health")
    health = analysis.Pump_health(df)
    st.write(health)

    # -------- ALERTS --------
    st.subheader("🚨 Alerts")
    alerts = monitoring.alerts(df)

    if "High Temperature" in alerts:
        st.error(alerts)
    elif "Low Pressure" in alerts:
        st.warning(alerts)
    elif "High Vibration" in alerts:
        st.error(alerts)
    else:
        st.success(alerts)

    # -------- GRAPHS --------
    st.subheader("📈 Live Trends")

    col1, col2 = st.columns(2)

    with col1:
        st.line_chart(df.set_index("Time")["Temperature"])

    with col2:
        st.line_chart(df.set_index("Time")["Pressure"])

    col3, col4 = st.columns(2)

    with col3:
        st.line_chart(df.set_index("Time")["Vibration"])

    with col4:
        df["Temp Trend"] = df["Temperature"].rolling(3).mean()
        st.line_chart(df.set_index("Time")["Temp Trend"])

    # -------- DATA TABLE --------
    st.subheader("📄 Latest Data")
    st.dataframe(df.tail(10))

else:
    st.warning("Waiting for MQTT data...")

# -------- AUTO REFRESH --------
time.sleep(2)
st.rerun()
===
import streamlit as st
import pandas as pd
import paho.mqtt.client as mqtt
import json
import time
import analysis
import monitoring

# ---------------- UI CONFIG ----------------
st.set_page_config(page_title="Digital Twin Dashboard", layout="wide")

st.title("🏭 Digital Twin - Pump Monitoring System")

# ---------------- SESSION STORAGE ----------------
if "history" not in st.session_state:
    st.session_state.history = []

# ---------------- MQTT SET UP ----------------
if "mqtt_client" not in st.session_state:
    # ---------------- MQTT CALLBACK ----------------
    def on_message(client, userdata, message):
        try:
            data = json.loads(message.payload.decode())
            st.session_state.history.append(data)
            # Keep history to max 100 points
            if len(st.session_state.history) > 100:
                st.session_state.history.pop(0)
        except Exception as e:
            print("Error in callback:", e)

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
    client.on_message = on_message
    try:
        client.connect("broker.hivemq.com", 1883)
        client.subscribe("project/machine/data")
        st.session_state.mqtt_client = client
    except Exception as e:
        st.error(f"MQTT connection failed: {e}")

# Process network traffic manually in the main thread
if "mqtt_client" in st.session_state:
    st.session_state.mqtt_client.loop(timeout=0.1)

# ---------------- DASHBOARD ----------------
if len(st.session_state.history) > 0:

    df = pd.DataFrame(st.session_state.history)
    if "Time" in df.columns:
        df["Time"] = pd.to_datetime(df["Time"], unit="s")
    latest = df.iloc[-1]

    # -------- METRICS --------
    col1, col2, col3 = st.columns(3)

    col1.metric("🌡 Temperature", f"{latest['Temperature']:.2f} °C")
    col2.metric("⚙ Vibration", f"{latest['Vibration']:.2f}")
    col3.metric("💧 Pressure", f"{latest['Pressure']:.2f}")

    # -------- HEALTH --------
    st.subheader("📊 Machine Health")
    health = analysis.Pump_health(df)
    st.write(health)

    # -------- ALERTS --------
    st.subheader("🚨 Alerts")
    alert_msg = monitoring.alerts(df)

    if alert_msg == "All systems normal":
        st.success(alert_msg)
    else:
        # Split by the double newline defined in monitoring.py
        for individual_alert in alert_msg.split("\n\n"):
            st.error(individual_alert)

    # -------- GRAPHS --------
    st.subheader("📈 Live Trends")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Temperature (°C)**")
        st.line_chart(df.set_index("Time")["Temperature"])

    with col2:
        st.markdown("**Pressure**")
        st.line_chart(df.set_index("Time")["Pressure"])

    col3, col4 = st.columns(2)

    with col3:
        st.markdown("**Vibration**")
        st.line_chart(df.set_index("Time")["Vibration"])

    with col4:
        df["Temp Trend"] = df["Temperature"].rolling(3).mean()
        # Droping NaNs to prevent Streamlit rendering warnings on the first 2 points
        st.markdown("**Temperature Trend**")
        st.line_chart(df.set_index("Time")["Temp Trend"].dropna())

    # -------- DATA TABLE --------
    st.subheader("📄 Latest Data")
    st.dataframe(df.tail(10))

else:
    st.warning("Waiting for MQTT data...")

# -------- AUTO REFRESH --------
time.sleep(2)
st.rerun()
```

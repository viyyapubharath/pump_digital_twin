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
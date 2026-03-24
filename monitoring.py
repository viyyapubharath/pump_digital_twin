def alerts(df):

    alerts = []

    Temp = df[df["Temperature"] > 73]
    Pressure = df[df["Pressure"] < 8]
    Vibration = df[df["Vibration"] > 0.8]

    if not Temp.empty:
        alerts.append(f"High Temperature:\n{Temp.tail(1)}")

    if not Pressure.empty:
        alerts.append(f"Low Pressure:\n{Pressure.tail(1)}")

    if not Vibration.empty:
        alerts.append(f"High Vibration:\n{Vibration.tail(1)}")

    if not alerts:
        return "All systems normal"

    return "\n\n".join(alerts)

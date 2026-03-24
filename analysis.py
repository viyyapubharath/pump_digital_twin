import pandas as pd

def Pump_life(df):
    return df.describe()

def Pump_health(df):
    Temp = df["Temperature"].mean()
    Vibration = df["Vibration"].max()
    Pressure = df["Pressure"].min()

    return {
        "Temperature": Temp,
        "Vibration": Vibration,
        "Pressure": Pressure
    }

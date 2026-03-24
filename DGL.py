import random
import time
from typing import Tuple

def simulation_steps(Time: float, Temperature: float, Pressure: float, Vibration: float) -> Tuple[float, float, float, float]:
    """
    Simulates a time step of the digital twin pump.
    Applies unbiased random noisy drift and occasionally introduces anomalies.
    """
    # 1. Apply unbiased random noisy drift to parameters
    Temperature += random.uniform(-0.2, 0.2)
    Vibration += random.uniform(-0.05, 0.05)   # Fixed biased positive drift
    Pressure += random.uniform(-0.2, 0.2)      # Fixed biased positive drift
    
    # 2. Add time delta (every loop cycle represents ~2 seconds based on publisher config)
    Time += 2.0 

    # 3. Handle anomalies using low probabilities
    if random.random() < 0.01:
        Temperature += random.uniform(5.0, 15.0)

    if random.random() < 0.01:
        Pressure += random.uniform(3.0, 5.0)

    if random.random() < 0.01:
        Vibration += random.uniform(0.5, 0.7)

    # 4. Limit the values after the anomalies so it doesn't cross the extreme physics limits indefinitely
    # Anomalies might briefly hit these numbers or be clamped to them for safety.
    Temperature = max(60.0, min(Temperature, 90.0))
    Vibration = max(0.1, min(Vibration, 1.0))
    Pressure = max(8.0, min(Pressure, 20.0))

    return float(Time), round(Temperature, 2), round(Pressure, 2), round(Vibration, 2)

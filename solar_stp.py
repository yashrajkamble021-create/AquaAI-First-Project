"""Solar STP monitor and controller (SIMULATION: no hardware needed)."""
import csv
import random
import time
from datetime import datetime
from pathlib import Path

LOG_FILE = Path(__file__).with_name("stp_readings.csv")
INTERVAL = 2  # seconds between readings

# Example limits only. Adjust for your plant and local discharge rules.
LIMITS = {"ph": (6.5, 9.0), "temp_c": (15, 40), "turbidity_ntu": (0, 30)}

# Starting values for the simulation
state = {"do": 2.5, "level": 50.0, "battery": 12.6}


def read_sensors(pump_on, blower_on):
    """Fake readings. Replace this function with real sensor code later."""
    state["do"] += (0.3 if blower_on else -0.3) + random.uniform(-0.05, 0.05)
    state["do"] = max(0.0, min(state["do"], 8.0))
    state["level"] += -6 if pump_on else 3
    state["level"] = max(0.0, min(state["level"], 100.0))
    state["battery"] += random.uniform(-0.1, 0.1)
    state["battery"] = max(11.0, min(state["battery"], 13.6))
    return {
        "ph": round(random.uniform(6.3, 8.5), 2),
        "temp_c": round(random.uniform(24, 34), 1),
        "turbidity_ntu": round(random.uniform(5, 35), 1),
        "do_mg_l": round(state["do"], 2),
        "level_pct": round(state["level"], 1),
        "battery_v": round(state["battery"], 2),
    }


def control(r, pump_on, blower_on):
    """Decide whether the pump and air blower should run."""
    # Pump: moves sewage from the collection tank to the aeration tank
    if r["level_pct"] >= 70:
        pump_on = True
    elif r["level_pct"] <= 30:
        pump_on = False

    # Blower: keeps dissolved oxygen (DO) up for the bacteria
    if r["do_mg_l"] < 2.0:
        blower_on = True
    elif r["do_mg_l"] > 3.0:
        blower_on = False

    # Save power when the battery is low (the blower gets priority)
    if r["battery_v"] < 11.8:
        pump_on = False

    return pump_on, blower_on


def check_alerts(r):
    alerts = []
    for name, (low, high) in LIMITS.items():
        if not low <= r[name] <= high:
            alerts.append(f"{name} out of range: {r[name]}")
    if r["battery_v"] < 11.8:
        alerts.append("battery low")
    if r["level_pct"] > 90:
        alerts.append("tank nearly full")
    return alerts


def save(row):
    new_file = not LOG_FILE.exists()
    with LOG_FILE.open("a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=row.keys())
        if new_file:
            writer.writeheader()
        writer.writerow(row)


def main():
    pump_on = blower_on = False
    print("Solar STP simulation running. Press Ctrl+C to stop.")
    try:
        while True:
            r = read_sensors(pump_on, blower_on)
            pump_on, blower_on = control(r, pump_on, blower_on)
            alerts = check_alerts(r)
            save({"time": datetime.now().isoformat(timespec="seconds"), **r,
                  "pump": int(pump_on), "blower": int(blower_on),
                  "alerts": "; ".join(alerts)})
            print(r, "| pump", "ON" if pump_on else "OFF",
                  "| blower", "ON" if blower_on else "OFF")
            for a in alerts:
                print("   ALERT:", a)
            time.sleep(INTERVAL)
    except KeyboardInterrupt:
        print(f"\nStopped. Readings saved in {LOG_FILE}")


if __name__ == "__main__":
    main()

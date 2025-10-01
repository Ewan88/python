import csv
import random
from datetime import datetime, timedelta
import math

def generate_csv(
    min_value,
    max_value,
    start_date,
    end_date,
    interval_minutes,
    gradient,
    channel,
    output_file
):
    # Parse dates
    start_dt = datetime.strptime(start_date, "%d/%m/%Y %H:%M")
    end_dt = datetime.strptime(end_date, "%d/%m/%Y %H:%M")
    interval = timedelta(minutes=interval_minutes)

    # Prepare timestamps
    timestamps = []
    current = start_dt
    while current <= end_dt:
        timestamps.append(current)
        current += interval

    # Helper: occupancy curve (higher in middle of day, lower at night)
    def occupancy_factor(dt):
        # Working hours: 8am-6pm, peak at 1pm
        hour = dt.hour + dt.minute / 60
        # Gaussian curve centered at 13:00, stddev=3
        peak = 13
        stddev = 3
        base = math.exp(-((hour - peak) ** 2) / (2 * stddev ** 2))
        # Weekend reduction
        if dt.weekday() >= 5:
            base *= 0.5
        return base

    # Generate channel data
    values = []
    for dt in timestamps:
        occ = occupancy_factor(dt)
        # Gradient: 0% = flat, 100% = full curve
        grad_factor = gradient / 100.0
        base_value = min_value + (max_value - min_value) * occ * grad_factor
        # Add daily/monthly variance
        daily_var = random.uniform(-0.05, 0.05) * (max_value - min_value)
        monthly_var = random.uniform(-0.1, 0.1) * (max_value - min_value) * ((dt.month - 1) / 11)
        noise = random.uniform(-0.02, 0.02) * (max_value - min_value)
        value = base_value + daily_var + monthly_var + noise
        value = max(min_value, min(max_value, value))
        values.append(round(value, 2))

    # Write CSV
    with open(output_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["", channel])
        for dt, val in zip(timestamps, values):
            writer.writerow([dt.strftime("%d/%m/%Y %H:%M"), val])

# Example usage:
if __name__ == "__main__":
    generate_csv(
        min_value=10,
        max_value=100,
        start_date="01/06/2024 00:00",
        end_date="07/06/2024 23:30",
        interval_minutes=30,
        gradient=100,
        channel="Electricity Consumption",
        output_file="output.csv"
    )
    # To run this file, open a terminal and execute:
    # python /c:/Projects/python/generate.py
    # This will generate 'output.csv' in the same directory.
import wmi
import time
# connecting to windows
computer = wmi.WMI()

def get_gpu_performance():

    engines = computer.Win32_PerfFormattedData_GPUPerformanceCounters_GPUEngine()

    gpu_readings =[]

    for engine in engines:
        try:
            utilization = float(engine.UtilizationPercentage)

            gpu_readings.append({
                "engine": engine.Name,
                "utilization": utilization
            })
        except (ValueError, TypeError):
            continue

        return gpu_readings


# Display GPU activity
def display_gpu_activity():

    print("\n========== GAMEPULSE LIVE GPU MONITOR ==========")
    readings = get_gpu_performance()
    if not readings:
        print("No Gpu performance counters available")
        return

    # Sorting from highest to lowest utilization
    readings.sort(
        key=lambda item: item["utilization"],
        reverse=True
    )

    # Display the 12 busiest GPU engines
    for reading in readings[:12]:
        print("\nEngine:", reading["engine"])

        print(
            "UTILIZATION:",
            f"{reading['utilization']:.2f}%"
        )

# Keep monitoring continously
if __name__ == "__main__":

    print("GamePulse GPU monitoring started.")
    print("Press CTRL + C to stop.")

    try:

        while True:
            display_gpu_activity()

            print("\nRefreshing in 2 seconds...")
            time.sleep(2)
    except KeyboardInterrupt:
        print("\nGPU monitoring stopped.")

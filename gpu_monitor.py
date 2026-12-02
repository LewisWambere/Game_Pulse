
import wmi
import psutil
import time
import re

from collections import defaultdict


# ============================================================
# GAMEPULSE - GPU MONITOR
# ============================================================

# Connect to Windows GPU performance counters
computer = wmi.WMI(namespace="root\\cimv2")


# ============================================================
# 1. PROCESS IDENTIFICATION
# ============================================================

def get_process_name(pid):

    try:
        return psutil.Process(pid).name()

    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return "Unavailable"


# ============================================================
# 2. GPU ENGINE MONITORING
# ============================================================

def get_gpu_performance():

    engines = computer.Win32_PerfFormattedData_GPUPerformanceCounters_GPUEngine()

    readings = []

    for engine in engines:

        try:

            utilization = float(engine.UtilizationPercentage)

            # Extract process ID
            pid_match = re.search(r"pid_(\d+)", engine.Name)

            # Extract engine type
            type_match = re.search(r"engtype_([^_]+)", engine.Name)

            # Extract GPU adapter LUID
            luid_match = re.search(
                r"luid_(0x[0-9a-fA-F]+)_"
                r"(0x[0-9a-fA-F]+)",
                engine.Name
            )

            pid = int(pid_match.group(1)) if pid_match else None

            engine_type = (
                type_match.group(1)
                if type_match else "Unknown"
            )

            luid = (
                f"{luid_match.group(1)}_{luid_match.group(2)}"
                if luid_match else "Unknown"
            )

            process_name = (
                get_process_name(pid)
                if pid else "Unknown"
            )

            readings.append({

                "pid": pid,
                "process": process_name,
                "engine": engine_type,
                "luid": luid,
                "utilization": utilization

            })

        except (ValueError, TypeError):
            continue

    return readings


# ============================================================
# 3. GPU MEMORY MONITORING
# ============================================================

def get_gpu_memory():

    memory_counters = computer.Win32_PerfFormattedData_GPUPerformanceCounters_GPUProcessMemory()

    memory_readings = []

    for item in memory_counters:

        try:

            # Extract process ID
            pid_match = re.search(r"pid_(\d+)", item.Name)

            # Extract adapter LUID
            luid_match = re.search(
                r"luid_(0x[0-9a-fA-F]+)_"
                r"(0x[0-9a-fA-F]+)",
                item.Name
            )

            if not pid_match:
                continue

            pid = int(pid_match.group(1))

            # Retrieve GPU memory usage
            shared = int(
                getattr(item, "SharedUsage", 0) or 0
            )

            dedicated = int(
                getattr(item, "DedicatedUsage", 0) or 0
            )

            luid = (
                f"{luid_match.group(1)}_{luid_match.group(2)}"
                if luid_match else "Unknown"
            )

            memory_readings.append({

                "pid": pid,
                "process": get_process_name(pid),
                "luid": luid,
                "shared_mb": shared / (1024 ** 2),
                "dedicated_mb": dedicated / (1024 ** 2)

            })

        except (ValueError, TypeError):
            continue

    return memory_readings


# ============================================================
# 4. GPU ENGINE DATA AGGREGATION
# ============================================================

def aggregate_gpu_engines(readings):

    applications = defaultdict(lambda: {

        "3D": 0,
        "Copy": 0,
        "VideoDecode": 0,
        "VideoEncode": 0,
        "Compute": 0,
        "Other": 0

    })

    for item in readings:

        # Group by process ID, process name and adapter
        key = (
            item["pid"],
            item["process"],
            item["luid"]
        )

        engine = item["engine"]

        if engine not in applications[key]:
            engine = "Other"

        # Keep the highest reading for each engine
        applications[key][engine] = max(

            applications[key][engine],
            item["utilization"]

        )

    return applications


# ============================================================
# 5. GPU MEMORY AGGREGATION
# ============================================================

def aggregate_gpu_memory(memory_readings):

    memory_summary = defaultdict(lambda: {

        "shared": 0,
        "dedicated": 0

    })

    for item in memory_readings:

        key = (
            item["pid"],
            item["process"],
            item["luid"]
        )

        memory_summary[key]["shared"] += item["shared_mb"]

        memory_summary[key]["dedicated"] += item["dedicated_mb"]

    return memory_summary


# ============================================================
# 6. DISPLAY GPU ENGINE ACTIVITY
# ============================================================

def display_gpu_engines(applications):

    print("\nGPU ENGINE ACTIVITY")

    print("-" * 90)

    print(

        f"{'APPLICATION':<24}"
        f"{'PID':<9}"
        f"{'GPU LUID':<25}"
        f"{'3D':>7}"
        f"{'COPY':>8}"
        f"{'DECODE':>9}"

    )

    print("-" * 90)

    sorted_apps = sorted(

        applications.items(),

        key=lambda x: max(x[1].values()),

        reverse=True

    )

    for (pid, process, luid), engines in sorted_apps[:15]:

        print(

            f"{process[:23]:<24}"
            f"{str(pid):<9}"
            f"{luid[-16:]:<25}"
            f"{engines['3D']:>6.1f}%"
            f"{engines['Copy']:>7.1f}%"
            f"{engines['VideoDecode']:>8.1f}%"

        )


# ============================================================
# 7. DISPLAY GPU MEMORY
# ============================================================

def display_gpu_memory(memory_summary):

    print("\nGPU MEMORY USAGE")

    print("-" * 90)

    print(

        f"{'APPLICATION':<24}"
        f"{'PID':<9}"
        f"{'GPU LUID':<25}"
        f"{'SHARED MB':>12}"
        f"{'DEDICATED MB':>15}"

    )

    print("-" * 90)

    sorted_memory = sorted(

        memory_summary.items(),

        key=lambda x: (
            x[1]["shared"] + x[1]["dedicated"]
        ),

        reverse=True

    )

    for (pid, process, luid), memory in sorted_memory[:15]:

        print(

            f"{process[:23]:<24}"
            f"{str(pid):<9}"
            f"{luid[-16:]:<25}"
            f"{memory['shared']:>12.2f}"
            f"{memory['dedicated']:>15.2f}"

        )


# ============================================================
# 8. MAIN GPU MONITOR DISPLAY
# ============================================================

def display_gpu_activity():

    readings = get_gpu_performance()

    memory_readings = get_gpu_memory()

    applications = aggregate_gpu_engines(readings)

    memory_summary = aggregate_gpu_memory(memory_readings)

    print("\n" + "=" * 90)

    print("                       GAMEPULSE LIVE GPU MONITOR")

    print("=" * 90)

    print("GPU engine counters:", len(readings))

    active_engines = [

        item for item in readings

        if item["utilization"] > 0

    ]

    print("Active GPU engines:", len(active_engines))

    display_gpu_engines(applications)

    display_gpu_memory(memory_summary)


# ============================================================
# 9. APPLICATION ENTRY POINT
# ============================================================

if __name__ == "__main__":

    print("GamePulse GPU Monitor started.")

    print("Monitoring GPU activity and memory.")

    print("Refresh interval: 2 seconds.")

    print("Press CTRL + C to stop.")

    try:

        while True:

            display_gpu_activity()

            time.sleep(2)

    except KeyboardInterrupt:

        print("\nGamePulse GPU Monitor stopped.")


import wmi
import psutil
import re

computer = wmi.WMI(
    namespace="root\\cimv2"
)

engines = computer.Win32_PerfFormattedData_GPUPerformanceCounters_GPUEngine()

print("\n========== GAMEPULSE GPU MAPPING ==========")

seen = set()

for engine in engines:

    name = engine.Name

    pid_match = re.search(r"pid_(\d+)", name)
    luid_match = re.search(r"luid_(0x[0-9a-fA-F]+)_"
                           r"(0x[0-9a-fA-F]+)", name)

    if not luid_match:
        continue

    pid = int(pid_match.group(1)) if pid_match else None

    luid = f"{luid_match.group(1)}_{luid_match.group(2)}"

    key = (luid, pid)

    if key in seen:
        continue

    seen.add(key)

    try:
        process_name = psutil.Process(pid).name() if pid else "Unknown"
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        process_name = "Unavailable"

    print(f"LUID: {luid}")
    print(f"PID: {pid}")
    print(f"Process: {process_name}")
    print("-" * 40)

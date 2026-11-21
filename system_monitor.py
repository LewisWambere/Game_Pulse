import psutil
import wmi
import platform

#1. We Get CPU Information
def get_cpu_info():
    return {
    "usage": psutil.cpu_percent(interval=1),
    "cores": psutil.cpu_count(logical=False),
    "threads": psutil.cpu_count(logical=True),
    "frequency": psutil.cpu_freq().current if psutil.cpu_freq()else 0
}

#2 Get Ram Information
def get_ram_info():
    memory = psutil.virtual_memory()

    return {
        "total": round(memory.total / (1024 ** 3), 2),
        "used": round(memory.used / (1024 ** 3), 2),
        "available": round(memory.available / (1024 ** 3), 2),
        "usage":memory.percent
    }

#3. Get disk information
def get_disk_info():
    disk = psutil.disk_usage("C:\\")

    return {
        "total": round(disk.total / (1024 ** 3), 2),
        "used": round(disk.used / (1024 ** 3), 2),
        "free": round(disk.free / (1024 ** 3), 2),
        "usage": disk.percent
    }

#4. Detect graphics cards
def get_gpu_info():
    graphics_cards = []

    try:
        computer = wmi.WMI()

        for gpu in computer.Win32_VideoController():
            graphics_cards.append({
                "name": gpu.Name,
                "driver": gpu.DriverVersion,
                "memory": gpu.AdapterRam
            })
    except Exception as error:
        print("GPU detection error:", error)

    return graphics_cards

#5. Get Running Processes
def get_processes():
    processes = []

    for process in psutil.process_iter(
        ["pid", "name", "cpu_percent", "memory_percent"]
    ):
        try:
            processes.append(process.info)

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    processes.sort(
        key=lambda process: process["memory_percent"] or 0,
        reverse=True
    )

    return processes

#6. Get Operating System Information
def get_os_info():
    return {
        "system": platform.system(),
        "version": platform.version(),
        "processor": platform.processor()
    }

#7. Test all monitoring functions
if __name__ == "__main__":

    print("\n===== GAMEPULSE SYSTEM MONITOR =====")

    print("\nCPU INFORMATION")
    print(get_cpu_info())

    print("\nRAM INFORMATION")
    print(get_ram_info())

    print("\nDISK INFORMATION")
    print(get_disk_info())

    print("\nGRAPHICS CARDS")
    for gpu in get_gpu_info():
        print(gpu)

    print("\nOPERATING SYSTEM")
    print(get_os_info())

    print("\nTOP 5 PROCESSES BY MEMORY")
    for process in get_processes()[:5]:
        print(process)

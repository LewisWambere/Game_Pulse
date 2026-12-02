import psutil
import os


#  Display all running processes
def show_processes():
    processes = []
    for process in psutil.process_iter(
        ["pid", "name", "memory_percent", "cpu_percent"]
    ):
        try:
            processes.append(process.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue


#Sort by Ram Usage
    processes.sort(
        key=lambda p: p["memory_percent"] or 0,
        reverse=True
    )

    print("\n========== GAMEPULSE PROCESS MANAGER ==========")
    print(f"{'PID':<10} {'PROCESS NAME':<30} {'RAM %':<10} {'CPU %'}")
    print("-" * 70)

    for process in processes[:25]:

        print(
            f"{process['pid']:<10} "
            f"{str(process['name']):<30} "
            f"{process['memory_percent'] or 0:<10.2f} "
            f"{process['cpu_percent'] or 0:.2f}"
        )

# Search for a running application.
def search_process():

    search_name = input("\nEnter application name: ").lower()
    print("\nSEARCH RESULTS")
    print("-" * 50)

    found = False

    for process in psutil.process_iter(["pid", "name"]):

        try:
            name = process.info["name"] or ""

            if search_name in name.lower():

                print(
                    f"PID: {process.info['pid']} | "
                    f"Name: {name}"
                )

                found = True
        except (psutil.NoSuchProcess, psutil.AcessDenied):
            continue

    if not found:
        print("No matching processes found.")

# Safely terminate a selected process
def end_process():

    try:
        pid = int(input("\nEnter the PID to terminate"))

        if pid <= 4 or pid == os.getpid():
            print("This process cannot be terminated through GamePulse.")
            return

        process = psutil.Process(pid)


        # Refresh process details before acting
        name = process.name()

        protected_processes = {
            "system", "registry", "smss.exe",
            "csrss.exe", "wininit.exe",
            "services.exe", "lsass.exe",
            "winlogon.exe", "svchost.exe"

        }

        if name.lower() in protected_processes:
            print("Protected Windows process. Operation cancelled.")
            return 

        print(f"\nSelected process: {name}")
        print(f"Process ID: {pid}")

        confirmation = input(
            "Type YES to terminate this process: "
        )

        if confirmation != "YES":
            print("Operation cancelled.")
            return

        process.terminate()

        try:
            process.wait(timeout=3)
            print(f"{name} was terminated successfully.")

        except psutil.TimeoutExpired:
            print("Process did not exit in time. No forced termination performed.")

    except ValueError:
        print("Please enter a valid numeric PID.")

    except psutil.NoSuchProcess:
        print("Process no longer exists.")

    except psutil.AccessDenied:
        print("Access denied. Windows may be protecting this process.")


# Main application menu
def main():

    while True:

        print("\n========== GAMEPULSE ==========")
        print("1. View running processes")
        print("2. Search for a process")
        print("3. End a process")
        print("4. Exit")

        choice = input("\nChoose an option: ")

        if choice == "1":
            show_processes()

        elif choice == "2":
            search_process()

        elif choice == "3":
            end_process()

        elif choice == "4":
            print("GamePulse shutting down...")
            break

        else:
            print("Invalid option. Try again.")


if __name__ == "__main__":
    main()

    
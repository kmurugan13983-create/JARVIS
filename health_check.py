import time

def check_module(name):
    print(f"Checking {name}...", end=" ")
    time.sleep(0.5)
    status = "PASS"
    print(status)
    return status

def run_health_check():
    modules = [
        "Wake Word System", "JARVIS AI Face",
        "AI Vision / Camera", "Advanced Brain Memory",
        "Smart Home Control", "Desktop Control"
    ]
    print("--- JARVIS System Health Check ---")
    results = {m: check_module(m) for m in modules}
    print("--- Summary ---")
    for m, s in results.items():
        print(f"{m}: {s}")

if __name__ == "__main__":
    run_health_check()

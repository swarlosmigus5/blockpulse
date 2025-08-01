# block_pulse/utils/cleanup.py
import os
from datetime import datetime, timedelta

ALERTS_LOG_FILE = "/data/alerts.log"
RETENTION_DAYS = 3

def cleanup_alerts_log():
    if not os.path.exists(ALERTS_LOG_FILE):
        print("alerts.log does not exist, skipping.")
        return

    cutoff = datetime.now() - timedelta(days=RETENTION_DAYS)
    new_lines = []

    with open(ALERTS_LOG_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    current_block = []
    block_date = None

    for line in lines:
        if line.startswith("--- "):
            # New block
            if current_block and block_date:
                if block_date >= cutoff:
                    new_lines.extend(current_block)
            current_block = [line]
            try:
                block_date = datetime.strptime(line.strip("--- \n"), "%Y-%m-%d %H:%M:%S")
            except ValueError:
                block_date = None
        else:
            current_block.append(line)

    # Last block
    if current_block and block_date and block_date >= cutoff:
        new_lines.extend(current_block)

    with open(ALERTS_LOG_FILE, "w", encoding="utf-8") as f:
        f.writelines(new_lines)

    print("alerts.log cleanup complete.")

if __name__ == "__main__":
    cleanup_alerts_log()

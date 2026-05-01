"""Run wine quality batch prediction every 10 minutes."""

import subprocess
import sys
import time
from datetime import datetime

import schedule

INTERVAL_MINUTES = 10


def job() -> None:
    print(
        f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] "
        "Scheduler triggered — running wine quality batch prediction."
    )
    subprocess.run([sys.executable, "predict_batch.py"])


if __name__ == "__main__":
    print(
        f"Wine quality scheduler started. Running every {INTERVAL_MINUTES} minutes."
    )
    print("Press Ctrl+C to stop.\n")

    job()
    schedule.every(INTERVAL_MINUTES).minutes.do(job)

    while True:
        schedule.run_pending()
        time.sleep(1)

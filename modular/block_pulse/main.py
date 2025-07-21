# block_pulse/main.py
from block_pulse.scheduler.jobs import run_hourly_job

if __name__ == '__main__':
    run_hourly_job()

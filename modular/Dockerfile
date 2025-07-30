FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy all project files
COPY block_pulse ./block_pulse
COPY config.py main.py .  # Include these if they exist at the root

CMD ["python", "-m", "block_pulse.scheduler.jobs"]

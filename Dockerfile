FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy entire block_pulse module
COPY modular/block_pulse ./block_pulse

# Set default command (hourly job)
CMD ["python", "-m", "block_pulse.scheduler.jobs"]

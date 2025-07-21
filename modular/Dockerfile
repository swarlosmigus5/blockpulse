# Use a lightweight Python base image for ARM (works on Raspberry Pi 5)
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy project files
COPY . .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Environment variables (you can override these with docker run)
ENV PYTHONUNBUFFERED=1

# Run the hourly job script
CMD ["python", "-m", "block_pulse.scheduler.jobs"]
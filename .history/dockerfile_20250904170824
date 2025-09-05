FROM python:3.10-slim

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .


RUN pip install --no-cache-dir --root-user-action=ignore -r requirements.txt
# Copy project files
COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

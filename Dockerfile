FROM python:3.11-slim

RUN apt-get update && apt-get install -y g++ cmake make && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/cpp/ src/cpp/
RUN cd src/cpp && mkdir -p build && cd build && cmake .. && make

COPY src/ src/
COPY .env .env

EXPOSE 8000
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]

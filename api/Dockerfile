# Használjunk hivatalos Python alapképet
FROM python:3.11-slim

# Munkakönyvtár beállítása
WORKDIR /app

# Függőségek másolása és telepítése
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# A teljes api mappa tartalmának (main.py és a .pkl fájlok) másolása a konténerbe
COPY . .

# Port kiajánlása
EXPOSE 8000

# API elindítása (a host 0.0.0.0 kötelező a Dockerben!)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
FROM python:3.10-slim

WORKDIR /app

# Instalamos dependencias del sistema necesarias para compilar algunas librerías (como chromadb)
RUN apt-get update && apt-get install -y build-essential && rm -rf /var/lib/apt/lists/*

# Copiamos e instalamos las dependencias de Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos todo el código fuente al contenedor
COPY . .

# Exponemos el puerto de Streamlit
EXPOSE 8501

# El contenedor primero preparará el espacio de trabajo (Fase 1) y luego levantará la web
CMD ["sh", "-c", "python init_workspace.py && streamlit run app.py --server.port=8501 --server.address=0.0.0.0"]
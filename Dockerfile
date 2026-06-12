# Menggunakan image Python resmi yang stabil
FROM python:3.10-slim

# Atur environment variables agar Python berjalan efisien di Docker
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Instal dependensi sistem yang diperlukan untuk beberapa pustaka AI
RUN apt-get update && apt-get install -y build-essential curl git && rm -rf /var/lib/apt/lists/*

# Salin file requirements terlebih dahulu
COPY requirements.txt .

# Instal pustaka Python
RUN pip install --no-cache-dir -r requirements.txt

# Download data NLTK (WordNet untuk kamus) saat build agar tersedia secara offline
RUN python -c "import nltk; nltk.download('wordnet'); nltk.download('omw-1.4')"

# Salin seluruh kode program ke dalam container
COPY . .

# Expose port yang digunakan oleh web Streamlit
EXPOSE 8501

# Jalankan aplikasi saat container dimulai
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
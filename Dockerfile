FROM python:3.11-slim

# Dependencias de sistema mínimas (la conversión .docx es nativa con python-docx;
# ya no se requiere pandoc)
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Establecer directorio de trabajo
WORKDIR /app

# La app sabe que corre en el contenedor (Google Drive no puede autorizar con navegador aquí).
ENV AGENTE_SGSST_DOCKER=1

# Copiar el código fuente del proyecto
COPY . /app

# Instalar el paquete (entrada CLI: agente-sgsst). Como el proyecto usa uv_build
# como backend, pip resuelve el build system declarado en pyproject.toml.
RUN pip install --no-cache-dir -e . \
    && pip install --no-cache-dir \
    python-docx \
    google-api-python-client \
    google-auth-oauthlib \
    requests \
    openai \
    google-generativeai

# Comando por defecto: interface web Streamlit (puerto 8501).
# Alternativa CLI: docker compose run --rm agente-sgsst python -m agente_sgsst.main
CMD ["streamlit", "run", "app.py", "--server.address", "0.0.0.0", "--server.port", "8501"]

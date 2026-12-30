FROM python:3.14-slim@sha256:38252129834048ebaf378a26f982717f92dc6328708291e8638eb3d9c5940e58

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    HF_HOME=/tmp/huggingface \
    HF_HUB_CACHE=/tmp/huggingface/hub
WORKDIR /app
RUN apt-get update && \
    apt-get upgrade -y --no-install-recommends && \
    rm -rf /var/lib/apt/lists/*

RUN  addgroup --system appuser && adduser --system --ingroup appuser appuser \
      && chown -R appuser:appuser /app 

COPY --chown=appuser:appuser requirements.txt .


RUN python -m pip install --no-cache-dir --upgrade  pip "setuptools>=78.1.1" \
  && pip install --no-cache-dir -r requirements.txt


COPY --chown=appuser:appuser src/app.py ./src/app.py
COPY --chown=appuser:appuser models/model.pkl ./models/model.pkl

USER appuser 

EXPOSE 8000

CMD [ "uvicorn", "src.app:app", "--host", "0.0.0.0", "--port", "8000" ]


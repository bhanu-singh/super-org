FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir pip setuptools wheel \
  && pip install --no-cache-dir -e .
CMD ["uvicorn", "policy_engine.main:app", "--host", "0.0.0.0", "--port", "8082"]

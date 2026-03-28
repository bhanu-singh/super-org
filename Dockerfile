FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
COPY shared/pyproject.toml shared/README.md ./shared/
COPY shared/src ./shared/src
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir pip setuptools wheel \
  && pip install --no-cache-dir -e ./shared \
  && pip install --no-cache-dir -e .
CMD ["uvicorn", "org_adaptor.main:app", "--host", "0.0.0.0", "--port", "8080"]

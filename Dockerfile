FROM python:3.14-slim
RUN pip install --no-cache-dir uv==0.13.5
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-install-project --no-cache
ENV PATH="/app/.venv/bin:${PATH}" PYTHONDONTWRITEBYTECODE=1
COPY assignment2.py prediction.py features.py import_lots.py test_serving.py ./
COPY final/model.joblib final/metadata.json final/example.json ./final/
COPY data/derived/queens.sqlite ./data/derived/
EXPOSE 8000
CMD ["uvicorn", "assignment2:app", "--host", "0.0.0.0", "--port", "8000"]

FROM python:3.13-slim

WORKDIR /srv
COPY src ./src
COPY data/original/practice-data.csv ./data/original/

# Run as a normal user, not root
RUN useradd --no-create-home appuser
USER appuser

ENV PYTHONUNBUFFERED=1
EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=3s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"

CMD ["python", "src/app.py"]

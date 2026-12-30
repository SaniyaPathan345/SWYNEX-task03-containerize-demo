FROM python:3.13-slim

WORKDIR /srv
COPY src ./src
COPY data/original/practice-data.csv ./data/original/

# Run as a normal user, not root
RUN useradd --no-create-home appuser
USER appuser

# Environment configuration (override with -e or --env-file)
ENV PYTHONUNBUFFERED=1 \
    PORT=8000 \
    DATA_FILE=data/original/practice-data.csv
EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=3s \
  CMD python -c "import os, urllib.request as u; u.urlopen('http://127.0.0.1:' + os.environ['PORT'] + '/health')"

CMD ["python", "src/app.py"]

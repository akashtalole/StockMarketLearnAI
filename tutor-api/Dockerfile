# Build from the repository root so claude-lock.json is included:
#   docker build -f tutor-api/Dockerfile -t varsity-tutor-api .
FROM python:3.12-slim
WORKDIR /srv
# claude-lock.jso[n] copies the lock file when it exists and is skipped when it doesn't.
COPY tutor-api/requirements.txt claude-lock.jso[n] /srv/
RUN pip install --no-cache-dir -r /srv/requirements.txt
COPY tutor-api/app.py /srv/tutor-api/app.py
ENV PORT=8080 TRUST_PROXY=1
EXPOSE 8080
CMD ["sh", "-c", "uvicorn app:app --app-dir tutor-api --host 0.0.0.0 --port ${PORT}"]

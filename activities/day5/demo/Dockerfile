FROM python:3.12-slim
WORKDIR /app
COPY d03_health.py .
USER 10001
EXPOSE 8000
CMD ["python","d03_health.py","--serve"]

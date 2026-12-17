FROM docker:cli AS cli
FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --from=cli /usr/local/bin/docker /usr/local/bin/docker
COPY manage.py .
COPY config config
COPY classroom classroom
COPY courses courses
RUN DJANGO_SECRET=build python manage.py collectstatic --noinput
USER 10001
CMD ["gunicorn","--no-control-socket","config.wsgi","-b","0.0.0.0:8000","-w","2","--threads","4","--timeout","90"]

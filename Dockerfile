FROM docker:cli AS docker
FROM python:3.13-slim AS common
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends git openssh-client && rm -rf /var/lib/apt/lists/* && useradd --uid 11000 --home-dir /home/git --create-home --shell /bin/sh git && mkdir /repos && chown git /repos
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY manage.py .
COPY siteconfig siteconfig
COPY lab lab
COPY grading grading
COPY courses courses
FROM common AS gateway
RUN apt-get update && apt-get install -y --no-install-recommends openssh-server && rm -f /etc/ssh/ssh_host_* && mkdir -p /run/sshd && usermod -p '*' git && chown root:root /home/git && chmod 755 /home/git
COPY ssh /app/ssh
CMD ["/app/ssh/start"]
FROM common AS worker
COPY --from=docker /usr/local/bin/docker /usr/local/bin/docker
USER git
CMD ["python","manage.py","grade"]
FROM common AS web
RUN APP_SECRET=build python manage.py collectstatic --noinput
USER git
CMD ["gunicorn","--no-control-socket","--workers=2","--threads=4","-b","0.0.0.0:8000","siteconfig.wsgi"]

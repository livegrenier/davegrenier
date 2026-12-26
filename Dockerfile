FROM python:3.15-alpine

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

RUN apk add --no-cache nginx supervisor curl && adduser -S -D -H -u 10001 app

WORKDIR /data
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY supervisord.conf gunicorn.py /etc/
COPY nginx.conf /etc/nginx/nginx.conf
COPY data .

EXPOSE 80
ENTRYPOINT ["/data/entrypoint.sh"]
CMD ["supervisord", "-c", "/etc/supervisord.conf"]

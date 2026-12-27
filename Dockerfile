FROM python:3.12.16-slim

WORKDIR /src

RUN groupadd --gid 10001 app \
    && useradd --uid 10001 --gid 10001 --no-create-home app

COPY ./client.py .

USER app

CMD ["python3","client.py"]
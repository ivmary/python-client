FROM python:3.12.16-slim

WORKDIR /src

COPY ./client.py .

CMD ["python3","client.py"]
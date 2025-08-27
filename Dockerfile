FROM python:3.12-slim

WORKDIR /app
COPY . .

RUN pip install pymongo

EXPOSE 3000 5000

CMD ["sh", "-c", "python socket_server.py & python main.py"]

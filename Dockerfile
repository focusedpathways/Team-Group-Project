FROM python:3.11-slim

# A container has no web browser, so BROWSER prints the link to open instead.
ENV PYTHONUNBUFFERED=1 \
    TERM=xterm-256color \
    SEARCH_HISTORY_FILE=/data/search_history.json \
    BROWSER="echo Open this link on your computer %s"

WORKDIR /app
COPY *.py ./
COPY tests ./tests

# All saved data lives in /data, which docker-compose.yml keeps in a volume.
# The apps save their CSV files next to the code, so link those into /data.
RUN mkdir /data \
    && ln -s /data/contacts.csv contacts.csv \
    && ln -s /data/todo_list.csv todo_list.csv
VOLUME /data

CMD ["python", "main.py"]

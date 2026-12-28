FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    TERM=xterm-256color \
    SEARCH_HISTORY_FILE=/data/search_history.json

WORKDIR /app
COPY main.py menu.py contacts.py internet_search.py todo_list.py ./
COPY tests ./tests

# History is saved here; mount a volume to keep it between runs.
RUN mkdir /data
VOLUME /data

# Run the phone:   docker run -it --rm -v phone_data:/data team-phone
# Run the tests:   docker run --rm team-phone python -m unittest discover -s tests -v
CMD ["python", "menu.py"]

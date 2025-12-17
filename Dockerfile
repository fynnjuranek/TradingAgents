FROM python:3.12-slim

ADD . .

#RUN apk add --no-cache curl build-base cargo rust gcc musl-dev libffi-dev
#RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
#RUN pip install -r requirements.txt
#RUN pip install --prefer-binary --no-cache-dir -r requirements.txt
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        curl build-essential cargo rustc gcc libffi-dev && \
    rm -rf /var/lib/apt/lists/*

RUN pip install --prefer-binary --no-cache-dir -r requirements.txt

CMD ["python", "-u", "./main.py"]

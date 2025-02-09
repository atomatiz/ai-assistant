ARG AI_ASSISTANT_IMAGE

# Stage 1
FROM ${AI_ASSISTANT_IMAGE} AS Dependencies

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    tesseract-ocr libtesseract-dev && \
    rm -rf /var/lib/apt/lists/* && \
    pip install --upgrade pip setuptools wheel

COPY requirements.txt /app/

RUN pip install --no-cache-dir --upgrade -r requirements.txt


# Stage 2
FROM ${AI_ASSISTANT_IMAGE} AS Production

WORKDIR /app

COPY --from=Dependencies /usr/local /usr/local
COPY --from=Dependencies /app /app

ARG APP_ENV
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt /app/

RUN --mount=type=secret,id=OPENAI_API_KEY \
    --mount=type=secret,id=GEMINI_API_KEY \
    --mount=type=secret,id=OPENAI_MODEL \
    --mount=type=secret,id=GEMINI_MODEL \
    --mount=type=secret,id=REDIS_HOST \
    --mount=type=secret,id=REDIS_PORT \
    --mount=type=secret,id=REDIS_USER \
    --mount=type=secret,id=REDIS_PASS \
    --mount=type=secret,id=ALLOWED_HOST_1 \
    --mount=type=secret,id=ALLOWED_HOST_2 \
    --mount=type=secret,id=GOOGLE_PRIVATE_KEY_FILE \
    --mount=type=secret,id=GOOGLE_CLIENT_EMAIL \
    --mount=type=secret,id=GOOGLE_SERVICE_ACCOUNT_CLIENT_ID \
    --mount=type=secret,id=GOOGLE_PROJECT_ID \
    --mount=type=secret,id=PORT \
    echo OPENAI_API_KEY=$(cat /run/secrets/OPENAI_API_KEY)'\n'\
    GEMINI_API_KEY=$(cat /run/secrets/GEMINI_API_KEY)'\n'\
    OPENAI_MODEL=$(cat /run/secrets/OPENAI_MODEL)'\n'\
    GEMINI_MODEL=$(cat /run/secrets/GEMINI_MODEL)'\n'\
    REDIS_HOST=$(cat /run/secrets/REDIS_HOST)'\n'\
    REDIS_PORT=$(cat /run/secrets/REDIS_PORT)'\n'\
    REDIS_USER=$(cat /run/secrets/REDIS_USER)'\n'\
    REDIS_PASS=$(cat /run/secrets/REDIS_PASS)'\n'\
    ALLOWED_HOST_1=$(cat /run/secrets/ALLOWED_HOST_1)'\n'\ 
    ALLOWED_HOST_2=$(cat /run/secrets/ALLOWED_HOST_2)'\n'\
    ALLOWED_HOST_3=$(cat /run/secrets/ALLOWED_HOST_3)'\n'\
    ALLOWED_HOST_4=$(cat /run/secrets/ALLOWED_HOST_4)'\n'\
    GOOGLE_PRIVATE_KEY_FILE=$(cat /run/secrets/GOOGLE_PRIVATE_KEY_FILE)'\n'\
    GOOGLE_CLIENT_EMAIL=$(cat /run/secrets/GOOGLE_CLIENT_EMAIL)'\n'\
    GOOGLE_SERVICE_ACCOUNT_CLIENT_ID=$(cat /run/secrets/GOOGLE_SERVICE_ACCOUNT_CLIENT_ID)'\n'\
    GOOGLE_PROJECT_ID=$(cat /run/secrets/GOOGLE_PROJECT_ID)'\n'\
    PORT=$(cat /run/secrets/PORT) >> .env.${APP_ENV}

COPY . /app/

RUN pip cache clean && \ 
    rm -rf /root/.cache

CMD python main.py

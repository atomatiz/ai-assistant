# AI Assistant.

This is AI Assistant repo which is created by FastAPI, Redis, Websocket, Cloudhost, OpenAI, Gemini, Docker, External File/Image Processing Tools/Models, Github CI/CD.

## Running Locally

Find required variables in config file.
Create .env file and append variables with your value to .env.
We can run the application in VSCode or a terminal and it will be available at `ws://127.0.0.1:8000/api/ws/`.

```bash
python3 -m pip install --upgrade pip
pip3 install virtualenv
python3 -m virtualenv venv
source venv/bin/activate
pip3 install --no-cache-dir --upgrade -r requirements.txt
uvicorn main:app --reload
```

## Uptime checking endpoint

This endpoint returns the uptime of the application.

```bash
curl -X 'GET' \
  'http://127.0.0.1:8000/health' \
  -H 'accept: application/json'
```

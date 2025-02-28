# AI Assistant

This is AI Assistant repo which is created by: 
- FastAPI 
- Redis
- Websocket
- Cloudhost
- OpenAI
- Gemini
- Docker
- External File/Image Processing Tools/Models
- Github CI/CD

## Start app steps

1. Find required variables in config file<br>
2. Create .env file and append variables with your value to .env<br>
3. Setup and start app by following commands:

```bash
python3 -m pip install --upgrade pip
pip3 install virtualenv
python3 -m venv venv
source venv/bin/activate
pip install --no-cache-dir --upgrade -r requirements.txt
uvicorn main:app --reload
```

4. Shutdown app and exit virtual environment by following commands (optional):

```bash
Ctrl+C: on Windows
^+C: on MacOS
deactivate
```

## Main endpoint

This bidirectional communication endpoint is used to send the data from the client to the AI server and vice versa.

`ws://127.0.0.1:8000/api/ws/`

## Uptime checking endpoint

This endpoint returns the uptime of the application

```bash
curl -X 'GET' \
  'http://127.0.0.1:8000/health' \
  -H 'accept: application/json'
```

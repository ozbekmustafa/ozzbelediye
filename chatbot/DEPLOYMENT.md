# OzzBelediye Chatbot - Linux Deployment Guide

This guide explains how to deploy the OzzBelediye Chatbot (Python Backend) on a Linux server.

## Prerequisites

- Python 3.8+ installed
- MongoDB installed and running (or a remote MongoDB URI)
- `pip` (Python package manager)
- `git` (optional, for cloning)

## Installation

1.  **Clone or Copy the Project:**
    Copy the `ozzbelediye` folder to your Linux server (e.g., `/opt/ozzbelediye`).

2.  **Create a Virtual Environment (Recommended):**
    It's best practice to use a virtual environment to isolate dependencies.
    ```bash
    cd /opt/ozzbelediye
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
    *(If `requirements.txt` is missing, you can create it based on your imports: `pip install flask flask-cors python-dotenv requests pymongo openai`)*

4.  **Configure Environment Variables:**
    Create a `.env` file in the root directory (`/opt/ozzbelediye/.env`) and add your configuration:
    ```env
    MONGODB_URI=mongodb://localhost:27017/belediye_chatbot
    DB_NAME=belediye_chatbot
    WHAPI_BASE_URL=https://gate.whapi.cloud
    WHAPI_TOKEN=your_whapi_token_here
    OPENAI_API_KEY=your_openai_api_key_here
    test_mode=0
    PORT=8080
    ```

## Running the Application

### Option 1: Running Directly (Development/Simple)
You can run the application directly using Python. It will listen on the port defined in `.env` (PORT=8080).

```bash
# Activate venv if not active
source venv/bin/activate

# Run the app
python3 app.py
```

### Option 2: Running with Gunicorn (Production)
For production environments, it is recommended to use Gunicorn as the WSGI server.

1.  **Install Gunicorn:**
    ```bash
    pip install gunicorn
    ```

2.  **Run with Gunicorn:**
    ```bash
    # Run on port 8080 with 4 worker processes
    gunicorn -w 4 -b 0.0.0.0:8080 app:app
    ```

### Option 3: Running as a Systemd Service (Persistent)
To keep the app running in the background and restart automatically on boot:

1.  **Create a Service File:**
    ```bash
    sudo nano /etc/systemd/system/ozzbelediye.service
    ```

2.  **Add the Following Content:**
    (Adjust paths `/opt/ozzbelediye` and user `your_username` accordingly)
    ```ini
    [Unit]
    Description=OzzBelediye Chatbot Service
    After=network.target

    [Service]
    User=root
    WorkingDirectory=/opt/ozzbelediye
    Environment="PATH=/opt/ozzbelediye/venv/bin"
    EnvironmentFile=/opt/ozzbelediye/.env
    ExecStart=/opt/ozzbelediye/venv/bin/gunicorn -w 4 -b 0.0.0.0:8080 app:app
    Restart=always

    [Install]
    WantedBy=multi-user.target
    ```

3.  **Start and Enable the Service:**
    ```bash
    sudo systemctl daemon-reload
    sudo systemctl start ozzbelediye
    sudo systemctl enable ozzbelediye
    ```

4.  **Check Status:**
    ```bash
    sudo systemctl status ozzbelediye
    ```

## Verification
You can verify the app is running by sending a request to the root or health endpoint (if configured), or simply checking the logs.

```bash
curl http://localhost:8080/
```

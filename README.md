# Retell AI Webhook Server

A simple FastAPI webhook server to collect post-call analysis data from Retell AI.

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Server
```bash
python webhook_server.py
```

### 3. Expose Local Server (for Retell AI)
Since Retell AI needs a public URL, use ngrok to expose your local server:

```bash
# Install ngrok first, then run:
ngrok http 8000
```

### 4. Configure Retell AI
Use the ngrok URL in your Retell AI webhook settings:
```
https://your-ngrok-url.ngrok.io/webhook/retell
```

## Webhook Endpoints

- **Main Webhook**: `POST /webhook/retell` - Receives post-call analysis data
- **Health Check**: `GET /health` - Server health status
- **Root**: `GET /` - Basic server info

## Expected Data Structure

The webhook expects data with these fields:
- `first_name`
- `user_email`
- `user_number`
- `What Type of damage`
- `damage_amount`

## Console Output

When data is received, you'll see:
- Raw JSON data from Retell AI
- Extracted call analysis fields
- Additional metadata
- Timestamp and status information

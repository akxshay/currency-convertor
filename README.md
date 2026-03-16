# FX — Currency Converter

A live currency converter built with Flask and ExchangeRate-API.

## Setup

### 1. Get a free API key
Sign up at https://www.exchangerate-api.com (free, no credit card needed).
Copy your API key from the dashboard.

### 2. Set your API key

**On your computer (development):**
```bash
# Windows (Command Prompt)
set EXCHANGE_API_KEY=your_key_here

# Windows (PowerShell)
$env:EXCHANGE_API_KEY="your_key_here"

# Mac / Linux
export EXCHANGE_API_KEY=your_key_here
```

**On Render (production):**
Go to your web service → Environment → Add environment variable:
- Key: `EXCHANGE_API_KEY`
- Value: your key

### 3. Install and run
```bash
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

## Project Structure
```
currency/
├── app.py              # Flask backend + API calls
├── requirements.txt
├── templates/
│   └── index.html      # Main page
└── static/
    ├── style.css       # Styles
    └── app.js          # Frontend logic
```

## Features
- Convert between 25 currencies
- Live exchange rates via ExchangeRate-API
- Swap currencies button
- Quick amount buttons (100, 500, 1000…)
- Live rates table — click any rate to convert instantly
- Debounced input (no request spam)
- Deploy-ready with gunicorn

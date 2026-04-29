# WinAutoKit - Desktop Automation Toolkit

A Python toolkit that automates Windows applications using `pywinauto` and `pywin32`, with a FastAPI endpoint to trigger automations remotely.

## Features

- **Notepad Automation**: Create, edit, and save files in Notepad
- **Calculator Automation**: Perform calculations programmatically
- **FastAPI Remote Endpoint**: Trigger automations via HTTP requests
- **Logging & Monitoring**: Track all automation activities

## Project Structure

```
WinAutoKit/
├── automation/          # Automation bot implementations
│   ├── notepad_bot.py   # Notepad automation
│   └── calculator_bot.py # Calculator automation
├── api/                 # FastAPI application
│   └── main.py          # API endpoints
├── db/                  # Database & utilities
│   └── logger.py        # Logging configuration
├── tests/               # Unit tests
│   └── test_bots.py     # Bot tests
└── README.md            # This file
```

## Installation

### Prerequisites
- Python 3.8+
- Windows OS

### Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/WinAutoKit.git
cd WinAutoKit
```

2. Create a virtual environment:
```bash
python -m venv venv
venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Dependencies

- `pywinauto` - Windows UI automation
- `pywin32` - Windows API access
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `pytest` - Testing framework

## Usage

### Running the API Server

```bash
uvicorn api.main:app --reload
```

The API will be available at `http://localhost:8000`

### Example API Requests

#### Health Check
```bash
curl http://localhost:8000/health
```

#### Notepad Automation
```bash
curl -X POST http://localhost:8000/notepad/open
```

#### Calculator Automation
```bash
curl -X POST http://localhost:8000/calculator/calculate
```

## Testing

Run tests with pytest:
```bash
pytest tests/
```

## License

MIT License

## Author

Your Name
Note: This project requires Windows OS to run — pywinauto controls live desktop applications and cannot be deployed to cloud environments.
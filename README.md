# CineWave Agent CLI

The **CineWave Agent CLI** is a command-line interface that connects to the [`cinewave-core-api`](../cinewave-core-api/). It enables interaction with movie data, showtimes, and booking functionality, similar to how the CineWave web portal operates.

This app is designed to provide fast, flexible access to the CineWave ecosystem directly from the terminal.

## ✨ Features

* **CineAgent** is a virtual AI agent that provides information about the company, manages movie bookings, and assists with all cinema-related services.
* Connects to the [`cinewave-core-api`](../cinewave-core-api/) for real-time data
* Chat-style interaction through the command-line interface
* Supports core CineWave functionalities:

  * List movies
  * View showtimes
  * Manage bookings
  * And more — all from your terminal

## 📁 Folder Structure

```text
cinewave-agent-cli/
├── api/                   # Interfaces with cinewave-core-api
├── config/                # CLI configuration and constants
├── __init__.py            # Marks the package; may include setup logic if needed
├── .env.example           # Example environment configuration
├── .gitignore             # Files to exclude from version control
├── app.py                 # CLI application entry point
├── README.md              # Project documentation
└── requirements.txt       # Project dependencies
```

> **Note:** This repo is separate from [`cinewave-core-api`](../cinewave-core-api/), which must be running for the CLI to function.

## 🚀 Getting Started

### 1. Create a virtual environment

```bash
python -m venv .venv
```

### 2. Activate the virtual environment

#### 🔵 On **macOS/Linux**

```bash
source .venv/bin/activate
```

#### 🔵 On **Windows** (CMD)

```cmd
.venv\Scripts\activate.bat
```

#### 🔵 On **Windows** (PowerShell)

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the `.env.example` file and rename it to `.env`, then fill in the required values.

```bash
cp .env.example .env  # On Windows: use copy .env.example .env
```

### 5. Start the Core API

Make sure the [`cinewave-core-api`](../cinewave-core-api/) is running and accessible.

### 6. Run the CLI application

```bash
python app.py
```

## 📝 License

This project is licensed under the [MIT License](https://github.com/dileepadev/cinewave-demo-agent-cli/blob/main/LICENSE).

# FastAPI Chatbot

This project is a simple chatbot application built using FastAPI. The chatbot retrieves answers based on user queries using a TF-IDF and cosine similarity approach.

## Project Structure

```
fastapi-chatbot
├── static
│   ├── css
│   │   └── style.css
│   └── js
│       └── script.js
├── templates
│   └── index.html
├── app.py
├── chatbot.py
├── requirements.txt
└── README.md
```

## Setup Instructions

1. **Clone the repository:**
   ```
   git clone <repository-url>
   cd fastapi-chatbot
   ```

2. **Create a virtual environment:**
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install the required dependencies:**
   ```
   pip install -r requirements.txt
   ```

## Usage

1. **Run the FastAPI application:**
   ```
   python app.py
   ```

2. **Access the web interface:**
   Open your web browser and navigate to `http://localhost:8000`.

## Features

- User-friendly web interface for interacting with the chatbot.
- Handles various queries related to business hours, password resets, return policies, and more.
- Provides answers based on a predefined knowledge base.

## Dependencies

- FastAPI
- Uvicorn
- scikit-learn
- NLTK

## Contributing

Feel free to submit issues or pull requests for improvements or bug fixes.
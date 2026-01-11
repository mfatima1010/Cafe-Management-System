# Café Management System

A Flask-based café management system with AI chatbot integration using Gemini API and Supabase database.

## Features

- **Menu Management**: Get menu items from database
- **Order Management**: Place new orders and update existing orders
- **AI Chatbot**: Terminal-based chatbot using Gemini API
- **Flask API**: RESTful endpoints for Retell AI integration
- **Database**: Supabase integration for data storage

## Setup Instructions

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd <repo-name>
```

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate  # On Windows
# source venv/bin/activate  # On Mac/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Setup
1. Copy `.env.example` to `.env`
2. Fill in your actual API keys and URLs:
   - `SUPABASE_URL`: Your Supabase project URL
   - `SUPABASE_ANON_KEY`: Your Supabase anon key
   - `GEMINI_API_KEY`: Your Google Gemini API key

### 5. Database Setup
Make sure your Supabase database has the following tables:
- `menu_items`: item_id, item_name, category, price, is_available
- `orders`: order_id, items, delivery_address

### 6. Run the application

**Terminal Chatbot:**
```bash
python chatbot.py
```

**Flask API Server:**
```bash
python app.py
```

**Database Tools:**
```bash
python tools.py
```

## API Endpoints

- `GET /get-menu`: Get all menu items
- `POST /place-order`: Place a new order
- `POST /update-order`: Update an existing order

## Files

- `app.py`: Flask API server
- `chatbot.py`: Terminal chatbot with Gemini AI
- `tools.py`: Database functions and utilities
- `requirements.txt`: Python dependencies
- `.env`: Environment variables (not in git)
- `.env.example`: Template for environment variables
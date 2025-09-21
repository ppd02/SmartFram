# Smart Farming Platform Dependencies

This document lists all the dependencies used in the Smart Farming Platform project.

## Flask and Web Framework
- flask==2.3.3
- flask-login==0.6.2
- flask-sqlalchemy==3.1.1
- flask-wtf==1.2.1
- werkzeug==2.3.7
- gunicorn==23.0.0
- email-validator==2.1.0

## Database
- sqlalchemy==2.0.23
- psycopg2-binary==2.9.9

## Machine Learning and Data Processing
- joblib==1.3.2
- numpy==1.26.0
- scikit-learn==1.3.1
- pillow==10.1.0

## API Integrations
- requests==2.31.0
- sendgrid==6.10.0
- twilio==8.9.1

## External Services API Keys Required
- PERPLEXITY_API_KEY - For AI-powered chatbot functionality
- SENDGRID_API_KEY (optional) - For email notifications
- TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE_NUMBER (optional) - For SMS notifications

## Installation
On Replit, these dependencies are already configured in the environment.

If deploying elsewhere, you would install these packages using:
```
pip install -r requirements.txt
```

## Environment Configuration
The application requires the following environment variables:
- PERPLEXITY_API_KEY: API key for the Perplexity AI service
- SESSION_SECRET: Secret key for Flask session security
- DATABASE_URL: Connection string for the PostgreSQL database

## Development Tools
- pytest==7.4.2
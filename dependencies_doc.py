"""
Smart Farming Platform Dependencies Documentation

This file documents all the dependencies used in the Smart Farming Platform project.
"""

# Dictionary of dependencies organized by category
dependencies = {
    "flask_and_web": [
        "flask==2.3.3",
        "flask-login==0.6.2",
        "flask-sqlalchemy==3.1.1",
        "flask-wtf==1.2.1",
        "werkzeug==2.3.7",
        "gunicorn==23.0.0",
        "email-validator==2.1.0"
    ],
    "database": [
        "sqlalchemy==2.0.23",
        "psycopg2-binary==2.9.9"
    ],
    "machine_learning": [
        "joblib==1.3.2",
        "numpy==1.26.0",
        "scikit-learn==1.3.1", 
        "pillow==10.1.0"
    ],
    "api_integrations": [
        "requests==2.31.0",
        "sendgrid==6.10.0",
        "twilio==8.9.1"
    ],
    "development": [
        "pytest==7.4.2"
    ]
}

# API keys required for external services
api_keys = {
    "PERPLEXITY_API_KEY": "Required for AI-powered chatbot functionality",
    "SENDGRID_API_KEY": "Optional - For email notifications",
    "TWILIO_ACCOUNT_SID": "Optional - For SMS notifications",
    "TWILIO_AUTH_TOKEN": "Optional - For SMS notifications",
    "TWILIO_PHONE_NUMBER": "Optional - For SMS notifications"
}

# Environment configuration
environment_vars = {
    "PERPLEXITY_API_KEY": "API key for the Perplexity AI service",
    "SESSION_SECRET": "Secret key for Flask session security",
    "DATABASE_URL": "Connection string for the PostgreSQL database"
}

# Print all dependencies in a requirements.txt format
def generate_requirements_txt():
    """Generate requirements.txt content from the dependencies dictionary"""
    content = "# Smart Farming Platform Requirements\n\n"
    
    for category, packages in dependencies.items():
        content += f"# {category.replace('_', ' ').title()}\n"
        for package in packages:
            content += f"{package}\n"
        content += "\n"
    
    return content

def save_requirements_txt(filename="requirements.txt.example"):
    """Save requirements.txt content to a file"""
    with open(filename, "w") as f:
        f.write(generate_requirements_txt())
    return f"Requirements saved to {filename}"

if __name__ == "__main__":
    import sys
    
    print("Smart Farming Platform Dependencies")
    print("====================================")
    
    for category, packages in dependencies.items():
        print(f"\n{category.replace('_', ' ').title()}:")
        for package in packages:
            print(f"- {package}")
    
    print("\nRequired API Keys:")
    for key, description in api_keys.items():
        print(f"- {key}: {description}")
    
    print("\nEnvironment Configuration:")
    for var, description in environment_vars.items():
        print(f"- {var}: {description}")
    
    print("\nRequirements.txt Format:")
    print(generate_requirements_txt())
    
    # If "save" argument is provided, save to requirements.txt.example
    if len(sys.argv) > 1 and sys.argv[1] == "save":
        result = save_requirements_txt()
        print(f"\n{result}")
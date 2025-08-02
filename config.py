import os # Import os for environment variable handling
from dotenv import load_dotenv # Import load_dotenv to load environment variables from a .env file
import google.generativeai as genai # Import Google Generative AI library

def setup_gemini(): # Function to set up Google Gemini API
    load_dotenv() # Load environment variables from .env file
    api_key = os.getenv("GOOGLE_API_KEY") # Get the API key from environment variables
    if not api_key: # Check if the API key is not found
        raise ValueError("❌ GOOGLE_API_KEY not found in environment.") # Raise an error if API key is missing
    genai.configure(api_key=api_key) # Configure the Google Generative AI with the API key
    return genai.GenerativeModel('models/gemini-2.0-flash') # Return the configured GenerativeModel instance

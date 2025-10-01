import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure the API with your key
genai.configure(api_key=os.environ["GOOGLE_API_KEY"])

# List all available methods in the google.generativeai module
print("Available methods in google.generativeai:")
for attr in dir(genai):
    print(attr)

# Test the specific model using the correct method
model_name = "models/gemini-2.5-flash"
try:
    model = genai.GenerativeModel(model_name)
    response = model.generate_content("This is a test prompt for gemini-2.5-flash.")
    print(f"Response from {model_name}: {response.text}")
except Exception as e:
    print(f"Error using {model_name}: {e}")
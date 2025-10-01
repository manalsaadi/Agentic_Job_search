import os
from litellm import completion
from dotenv import load_dotenv

load_dotenv()

api_key = os.environ.get("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY environment variable not set.")

# Correct way: Prepend the provider to the model name
# This tells LiteLLM to use the google-generative-ai provider
# and to pass the API key directly.
model = "gemini/gemini-2.5-flash" 

try:
    response = completion(
        model=model,
        # The API key is passed here. LiteLLM knows what to do with it
        # because of the "gemini/" prefix.
        api_key=api_key, 
        messages=[{"role": "user", "content": "Say hello from Gemini 2.5 Flash!"}]
    )
    print("LiteLLM Gemini 2.5 Flash response:", response['choices'][0]['message']['content'])
except Exception as e:
    print("LiteLLM Gemini 2.5 Flash error:", e)
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel(
    "gemini-3-flash-preview",
    generation_config={"temperature": 0.2}
)

def call_llm(prompt):
    response = model.generate_content(prompt)
    return response.text

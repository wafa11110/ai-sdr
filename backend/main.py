from dotenv import load_dotenv
from fastapi import FastAPI
from google import genai
from google.genai import types

load_dotenv()
app = FastAPI()
client = genai.Client(http_options=types.HttpOptions(timeout=30_000))
@app.get("/hello")
def hello():
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents="Say hello in one sentence.",
    )
    return {"reply": response.text}

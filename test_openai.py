from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()  # load .env file

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

response = client.chat.completions.create(
    model="gpt-4.1",
    messages=[
        {"role": "system", "content": "Say hello."},
        {"role": "user", "content": "Hello model."}
    ]
)

print(response.choices[0].message.content)

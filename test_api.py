import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["GROQ_API_KEY"],
    base_url="https://api.groq.com/openai/v1",
)

response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
    messages=[{"role": "user", "content": "Say hello in one line"}],
)
print(response.choices[0].message.content)
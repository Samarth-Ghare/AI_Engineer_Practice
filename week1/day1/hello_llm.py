import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
  raise ValueError("Summary line: API key not found in environment variables. Please set the GROQ_API_KEY variable in your .env file or system environment variables.")

client = Groq(api_key = my_api_key)
model = "openai/gpt-oss-120b"
role="user"
prompt="Do you know who is MS Dhoni?"
message = {"role": role,
           "content": prompt
          }

messages = [message]

response = client.chat.completions.create(model=model, messages=messages)
print(response)
print("**************************************")
answer = response.choices[0].message.content


print(f"Answer: {answer}")

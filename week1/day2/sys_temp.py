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
prompt="Suggest a name for my AI Company startup"
message_system = {"role": role,
           "content": "You are a brand naming expert. Suggest a name for my AI Company startup. The name should be unique, catchy, and relevant to the AI industry."
          }

message = {"role": role,
           "content": prompt
          }

messages = [message_system, message]
# Temeperature is a parameter that controls the randomness of the model's output. A higher temperature (e.g., 0.8) will result in more diverse and creative responses, while a lower temperature (e.g., 0.2) will produce more focused and deterministic responses.

response = client.chat.completions.create(model=model, messages=messages, temperature=2)
#print(response)
print("**************************************")
answer = response.choices[0].message.content


print(f"Answer: {answer}")

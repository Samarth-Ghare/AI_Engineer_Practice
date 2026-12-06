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

from pydantic import BaseModel, EmailStr, constr
class Ticket(BaseModel):
  name: str
  address: str
  email: str
  phone_number: int
  issue: str
    
schema = Ticket.model_json_schema()
response_format = {
  "type": "json_object"
}

system_prompt = f"""Extract the personal information from the Ticket strictly in the following JSON format proper not in one line i want strict structured output: {schema}"""
message_system = {
  "role": "system",
  "content": system_prompt
}


text = "Hello My name is Samarth and your champa is not working? Can you please help me to fix it? my address is 1234, Bebadohol, Pune-410506. Email is abc@gmail.com, phone No. 8530305431 Please send me the details to my email address"

prompt=f"""This is a customer ticket . Please extract the personal information from this and show me"{text}]"""

message = {"role": role,
           "content": prompt
          }

messages = [message_system, message]

response = client.chat.completions.create(model=model, messages=messages, response_format = response_format,  temperature=2)


print("**************************************")
answer = response.choices[0].message.content


# print(f"Answer: {answer}")


import json
raw_json = answer
data_file = json.loads(raw_json)
ticket = Ticket(**data_file)

print(ticket.name)
print(ticket.address)
print(ticket.email)
print(ticket.phone_number)
print(ticket.issue)
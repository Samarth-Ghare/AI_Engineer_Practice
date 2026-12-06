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
prompt1 = "Hi!"
prompt2 = "What is the capital of France? give me answer in only 1 word"
prompt3="Do you know who is MS Dhoni? Give me answer in only 5 words"
prompts = [prompt1, prompt2, prompt3]


for prompt in prompts:
  message = {"role": role,
            "content": prompt
            }

  messages = [message]
  response = client.chat.completions.create(model=model, messages=messages, max_tokens=50)
  # print(response )
  usage = response.usage
  print(f"Prompt: {prompt} --> completion_tokens: {usage.completion_tokens}, prompt_tokens: {usage.prompt_tokens}, total_tokens: {usage.total_tokens} Finish Reason: {response.choices[0].finish_reason}")
  
# message = {"role": role,
#             "content": prompts
#             }

# messages = [message]
# response = client.chat.completions.create(model=model, messages=messages)

import time
import os
from pathlib import Path
import csv
import json
from pydantic import BaseModel, Field
from groq import Groq
from dotenv import load_dotenv
#from pypdf import PdfReader
#from docx import Document

load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError(
        "API key not found in environment variables."
    )

# 2. Initialize Groq Client

client = Groq(api_key=my_api_key)

model = "openai/gpt-oss-120b"

def llm_ans(prompt):
  message={
    "role": "user",
    "content": prompt
  }
  
  messages = [message]
  response = client.chat.completions.create(model = model, messages = messages)
  ans = response.choices[0].message.content
  return ans

bad_prompt = """
#Role:
You are a support assistant at a mobile/laptop company
#TASK: You have to classify a Issue in a Category
#Constraint: You have to classify the issue in one of three categories namely billing, technical, return.

# OUTPUT Format: 
Your Answer Should be in one word only. The One Word should Be one of the Categories given in Constraints.
# Example: For instance if user complaint says he want refund then category is Return.
# Fallback: If te issue is unrelated to any of the categories mentioned in constraints, then the anwer should be OTHER.
# This is a User Complaint:
My Leg is Break
"""

print(llm_ans(bad_prompt))
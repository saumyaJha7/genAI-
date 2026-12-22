import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key=os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)

response = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[
        {
            "role": "user",
            "content": "What is Generative AI?"
        }
    ]
)

# print(response.choices[0].message) # full message object
# print(response.choices[0].message.content) # actual answer text         
print(response.choices[0].message.role) # role of the message
print(response.choices[0].message.reasoning) # reasoning behind the answer

print(response.usage) # token usage information                                                                      
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key=os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)

model="openai/gpt-oss-20b"
messages=[
    {
        "role": "system",
        "content": "You are a helpful assistant who provides concise and accurate information. Always answer in 1-2 line sentences and wait for user to question in deep to answer the whole thing."
    },
    {
        "role": "user",
        "content": "What is the difference between supervised and unsupervised learning?"
    }
]


response = client.chat.completions.create(
    model=model,
    messages=messages,

    temperature=0.1,

)


print(response.choices[0].message.content)


                                                                     
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key=os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)

model="openai/gpt-oss-20b"

content1 = "Hi!"
content2 = "Explain the difference between supervised and unsupervised learning in machine learning ?"

for content in [content1, content2]:

    messages = [
        {"role": "user", "content": content},
    ]
    response = client.chat.completions.create(
        model=model,
        messages=messages,

        max_tokens=100,
        # without this , second ans will be long and iss case mai to cutoff ho rha bich m 
    )

    print(f"Input: {content}\nInput Tokens: {response.usage.prompt_tokens} \nOutput Tokens: {response.usage.completion_tokens}\nFinish Reason: {response.choices[0].finish_reason}\n\n")
                                                    
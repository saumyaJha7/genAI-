import os 
from groq import Groq
from dotenv import load_dotenv
from pydantic import BaseModel, ConfigDict

load_dotenv()

api_key=os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)

class Complaint(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
    name: str
    phone: str
    issue: str


# method 1 : In this simplified approach, we instruct the LLM to follow our schema rather than strictly enforcing it during generation. Pydantic raises a validation error if the received output doesn't match.

# response = client.chat.completions.create(
#     model="openai/gpt-oss-20b",
#     messages=[
#         {
#             "role": "system",
#             "content": f"Extract complaint details in JSON using this schema: {Complaint.model_json_schema()}"
#         },
#         {
#             "role": "user",
#             "content": "Hi my name is John Doe. I recently bought a product from your store. The product I received is defective and not working as expected. Please contact me at 555-123-4567 to resolve this issue."
#         }
#     ],
#     response_format={"type": "json_object"}
# )

# raw_output = response.choices[0].message.content

# complaint = Complaint.model_validate_json(raw_output)

# print(complaint.model_dump_json(indent=2))



response = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[
        {
            "role": "system",
            "content": f"Extract complaint details in JSON using this schema: {Complaint.model_json_schema()}"
        },
        {
            "role": "user",
            "content": "Hi my name is John Doe. I recently bought a product from your store. The product I received is defective and not working as expected. Please contact me at 555-123-4567 to resolve this issue."
        }
    ],
    response_format= {
        "type": "json_schema",
        "json_schema": {
            "name": "complaint",
            "strict": True,
            "schema": Complaint.model_json_schema()
        }
    }
)

raw_output = response.choices[0].message.content
complaint = Complaint.model_validate_json(raw_output)

print(complaint.name)
print(complaint.phone)
print(complaint.issue)

# print(complaint.model_dump_json(indent=2))
import os 
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)

# step 0 : ingestion ( creating knowledge base ) ... this is very simple implementation , isme hi problem aa rhi so think abt real cases 
knowledge_base = {
    "age" : "Saumya's age is 19 years.",
    "net worth" : "Total networth of Saumya is 2999."
}


# step 1 : retrieval
def retrieve_info(question):
    question = question.lower()

    if "age" in question:
        return knowledge_base["age"]
    elif "net worth" in question:
        return knowledge_base["net worth"]
    else:
        return None

# step 2 : augmentation
def augment_prompt(question):
    retrieved_info = retrieve_info(question)
    if retrieved_info:
        return f"You are a helpful assistant. Data: {retrieved_info} .Based on this information, answer the question: {question}"
    else:
        return question

# step 3 : generation
def generate_answer(question):
    augmented_prompt = augment_prompt(question)

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "system", "content": augmented_prompt},
            {"role": "user", "content": question}
        ]
    )

    return response.choices[0].message.content


# input_question = "What is Saumya's age?" # ofc will work 

# input_question = "What is Saumya's aage?" # this will not work coz of spelling mistake 
input_question = "How old is Saumya?" # but this will not work because of keyword matching in retrieval step and not semantic search

print(generate_answer(input_question))
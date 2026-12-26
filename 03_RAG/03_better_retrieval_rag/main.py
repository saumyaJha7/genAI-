import os
from dotenv import load_dotenv
from groq import Groq
from sentence_transformers import SentenceTransformer

load_dotenv() 

api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)

embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

# step 0 : ingestion / indexing 

# step 0.0 : get the knowledge base documents
documents = [
    "Employees receive 24 days of paid leave per year.",
   
    "Employees work from the office on Tuesday, Wednesday and Thursday. "
    "Monday and Friday are optional work-from-home days.",
   
    "Employees receive Rs 3000 per month for gym reimbursement.",
   
    "Employees can claim Rs 2000 per month for home internet.",
   
    "Employees have a 90 day notice period."
]

# step 0.1 : create embeddings for the documents
document_embeddings = embedding_model.encode(documents)

# print(document_embeddings.shape)  # should print (5, 384) for the all-MiniLM-L6-v2 model
# that is , 5 vectors of 384 dimensions each

# so we have two lists : documents and document_embeddings
# documents  # 5 original text chunks
# embeddings # NumPy array of shape (5, 384)
# so documents[0] is actual text/chunk and document_embeddings[0] is the corresponding embedding vector for that chunk



# step 1 : retrieval
def retrieve(user_query):

    # step 1.1 : create embedding for the user query
    query_embedding = embedding_model.encode(user_query) 

    # step 1.2 : generate similarity scores for each chunk
    scores = embedding_model.similarity(query_embedding, document_embeddings)

    # step 1.3 : return the top most relevant document based on the similarity scores
    best_index = scores.argmax().item()
    return documents[best_index]


# step 2 : augmentation
def augment(retrieved_document):
    return f"""
    You are an HR assistant.

    Answer questions using only the provided context.
    If the context does not contain the answer,
    say you do not have sufficient information.

    Context:
    {retrieved_document}
    """


# step 3 : generation
def generate(user_query, augmented_prompt):

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
                    {"role": "system", "content": augmented_prompt},
                    {"role": "user", "content": user_query}
        ]
    )

    return response.choices[0].message.content



# Now complete flow 
def rag(user_query):
    retrieved_context = retrieve(user_query)
    augmented_prompt = augment(retrieved_context)
    return generate(user_query, augmented_prompt)


print(rag("How many paid leaves?"))

# this is fine but one thing is missing here that is top_k retrieval 
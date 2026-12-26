from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2') # Load the model for generating embeddings ( 384 features )

text1 = "Mango is a tropical fruit that is sweet and juicy."
text2 = "I am virat kohli, the best cricketer in the world."

# Generate embeddings for the two sentences
embedding1 = model.encode(text1)
embedding2 = model.encode(text2)

# print("Embedding for text1:", embedding1[:10]) # Print first 10 features of the embedding for text1


score = model.similarity(embedding1, embedding2).item() # Calculate similarity score between the two sentences
print("Similarity score:", score)

from sentence_transformers import SentenceTransformer, util


model = SentenceTransformer("all-MiniLM-L6-v2")

sentence1 = "I use Terraform to automate AWS infrastructure."

sentence2 = "I provision cloud resources using Infrastructure as Code."

sentence3 = "I enjoy coding."

# Generate embeddings
embedding1 = model.encode(sentence1, convert_to_tensor=True)
embedding2 = model.encode(sentence2, convert_to_tensor=True)
embedding3 = model.encode(sentence3, convert_to_tensor=True)

print(len(embedding1))
print(embedding1[0])
print(embedding2[0])

# Calculate cosine similarity
similarity_1_2 = util.cos_sim(embedding1, embedding2)
similarity_1_3 = util.cos_sim(embedding1, embedding3)

print("Similarity between sentence 1 and 2:")
print(similarity_1_2.item())

print("\nSimilarity between sentence 1 and 3:")
print(similarity_1_3.item())

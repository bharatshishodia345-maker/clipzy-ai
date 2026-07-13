from sentence_transformers import SentenceTransformer

print("Loading Embedding Model...")

model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

print("Embedding Model Ready.")


def encode(sentences):

    return model.encode(
        sentences,
        convert_to_tensor=False
    )
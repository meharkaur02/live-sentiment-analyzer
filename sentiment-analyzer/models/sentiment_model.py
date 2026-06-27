from transformers import pipeline

# Using a lightweight Twitter-trained RoBERTa model
MODEL_NAME = "cardiffnlp/twitter-roberta-base-sentiment-latest"

_pipe = None

def load_model():
    global _pipe
    if _pipe is None:
        print(f"[Model] Loading {MODEL_NAME} ...")
        _pipe = pipeline(
            "sentiment-analysis",
            model=MODEL_NAME,
            tokenizer=MODEL_NAME,
            max_length=128,
            truncation=True,
        )
        print("[Model] Ready.")
    return _pipe

def predict(text: str) -> dict:
    """
    Returns: {'label': 'positive'|'neutral'|'negative', 'score': float}
    """
    pipe = load_model()
    result = pipe(text[:512])[0]
    label = result["label"].lower()  # normalize
    return {"label": label, "score": result["score"]}

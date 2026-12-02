import functools

import torch
from core.constants import TOXICITY_THRESHOLD
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
)

MODEL_NAME = "cointegrated/rubert-tiny-toxicity"


@functools.cache
def _load_model_and_tokenizer():
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)
    model.eval()
    return tokenizer, model


def get_toxicity_score(text: str) -> float:
    tokenizer, model = _load_model_and_tokenizer()

    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True,
    )

    with torch.inference_mode():
        logits = model(**inputs).logits[0]
        probabilities = torch.sigmoid(logits).cpu()

    non_toxic_probability = probabilities[0].item()
    dangerous_probability = probabilities[-1].item()

    return 1 - non_toxic_probability * (1 - dangerous_probability)


def is_toxic(text: str) -> bool:
    return get_toxicity_score(text) >= TOXICITY_THRESHOLD

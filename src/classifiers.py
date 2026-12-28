"""The trained models: the universal one, and one per language for hard cases."""

from pathlib import Path
from typing import Dict, Optional

import joblib
import numpy as np

# LinearSVC gives no probability, so this fixed value stands in for one.
SVM_CONFIDENCE = 0.75


class TextClassifier:
    """A saved vectorizer and model. `labels_path` is only needed when the model predicts numbers."""

    def __init__(self, model_path, vectorizer_path, labels_path=None):
        self.model = joblib.load(model_path)
        self.vectorizer = joblib.load(vectorizer_path)
        labels = joblib.load(labels_path) if labels_path else self.model
        self.categories = [str(c) for c in labels.classes_]

    def predict(self, text: str) -> Dict:
        """Classify normalised text. Returns category, confidence and the top 3."""
        features = self.vectorizer.transform([text])
        if hasattr(self.model, "predict_proba"):
            scores = self.model.predict_proba(features)[0]
            confidence = float(scores.max())
            top_3 = [{"category": self.categories[i], "confidence": float(scores[i])}
                     for i in np.argsort(scores)[-3:][::-1]]
        else:
            scores = self.model.decision_function(features)[0]
            confidence, top_3 = SVM_CONFIDENCE, []
        return {"category": self.categories[int(np.argmax(scores))], "confidence": confidence, "top_3": top_3}


class LanguageRouter:
    """Second opinion from a model trained on one language, when the LLM is not available."""

    # Measured on the handwritten tests: a higher value replaced good answers.
    THRESHOLD = 0.50

    FILES = {
        "arabic": ("arabic_models", "arabic_balanced_classifier.joblib", "arabic_balanced_vectorizer.joblib", None),
        "english": ("validation_models", "linear_svm.pkl", "tfidf_vectorizer.pkl", "label_encoder.pkl"),
        "code-switched": ("complex_codeswitched_models", "naive_bayes.pkl", "tfidf_vectorizer.pkl", "label_encoder.pkl"),
    }

    def __init__(self, models_dir: Path):
        self.models = {}
        for language, (folder, model, vectorizer, labels) in self.FILES.items():
            path = Path(models_dir) / folder
            self.models[language] = TextClassifier(path / model, path / vectorizer, labels and path / labels)

    def second_opinion(self, language: str, text: str, first: Dict) -> Optional[Dict]:
        """Return the language model's prediction if it should replace `first`, otherwise None."""
        model = self.models.get(language)
        if first["confidence"] >= self.THRESHOLD or model is None:
            return None
        # The English and mixed models know 7 of the 10 categories, so they cannot
        # judge a donation, a fine or a bank transfer.
        if first["category"] not in model.categories:
            return None
        second = model.predict(text)
        return second if second["confidence"] >= first["confidence"] else None

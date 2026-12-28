"""
Model Configurations for 4 Different APIs
Each API uses a different model with the same pipeline
"""

from pathlib import Path
from typing import Dict

# Base models directory
BASE_DIR = Path(__file__).parent.parent.parent
MODELS_DIR = BASE_DIR / "models"

# ============================================================================
# MODEL 1: Full Dataset Linear SVM (BEST - Universal Model)
# ============================================================================
MODEL_1_CONFIG = {
    "name": "full_dataset_linear_svm",
    "display_name": "Full Dataset Linear SVM",
    "description": "Highest accuracy universal model for all languages",
    "model_path": str(MODELS_DIR / "backup_filtered" / "full_dataset_linear_svm.joblib"),
    "vectorizer_path": str(MODELS_DIR / "production" / "full_dataset_tfidf_vectorizer.joblib"),
    "label_encoder_path": str(MODELS_DIR / "production" / "full_dataset_label_encoder.joblib"),
    "accuracy": 0.9843,
    "speed_ms": 0.0008,
    "size_kb": 391.47,
    "training_time": "2.99 minutes",
    "best_for": "Universal - All languages",
    "languages": ["english", "arabic", "code_switched"],
    "endpoint": "/api/v1/predict/svm"
}

# ============================================================================
# MODEL 2: Full Dataset Logistic Regression (Fast Alternative)
# ============================================================================
MODEL_2_CONFIG = {
    "name": "full_dataset_logistic_regression",
    "display_name": "Full Dataset Logistic Regression",
    "description": "Fast and accurate universal model",
    "model_path": str(MODELS_DIR / "production" / "full_dataset_logistic_regression.joblib"),
    "vectorizer_path": str(MODELS_DIR / "production" / "full_dataset_tfidf_vectorizer.joblib"),
    "label_encoder_path": str(MODELS_DIR / "production" / "full_dataset_label_encoder.joblib"),
    "accuracy": 0.9841,
    "speed_ms": 0.0007,
    "size_kb": 391.60,
    "training_time": "1.41 minutes",
    "best_for": "Universal - Balanced speed/accuracy",
    "languages": ["english", "arabic", "code_switched"],
    "endpoint": "/api/v1/predict/logistic"
}

# ============================================================================
# MODEL 3: Full Dataset Naive Bayes (Lightweight)
# ============================================================================
MODEL_3_CONFIG = {
    "name": "full_dataset_naive_bayes",
    "display_name": "Full Dataset Naive Bayes",
    "description": "Lightweight universal model",
    "model_path": str(MODELS_DIR / "production" / "full_dataset_naive_bayes.joblib"),
    "vectorizer_path": str(MODELS_DIR / "production" / "full_dataset_tfidf_vectorizer.joblib"),
    "label_encoder_path": str(MODELS_DIR / "production" / "full_dataset_label_encoder.joblib"),
    "accuracy": 0.9823,
    "speed_ms": 0.0007,
    "size_kb": 782.21,
    "training_time": "1.26 seconds",
    "best_for": "Universal - Very fast training",
    "languages": ["english", "arabic", "code_switched"],
    "endpoint": "/api/v1/predict/naive-bayes"
}

# ============================================================================
# MODEL 4: Validation Logistic Regression (Proven Fallback)
# ============================================================================
MODEL_4_CONFIG = {
    "name": "validation_logistic_regression",
    "display_name": "Validation Logistic Regression",
    "description": "Proven model with extensive testing",
    "model_path": str(MODELS_DIR / "validation_models" / "logistic_regression.pkl"),
    "vectorizer_path": str(MODELS_DIR / "validation_models" / "tfidf_vectorizer.pkl"),
    "label_encoder_path": str(MODELS_DIR / "validation_models" / "label_encoder.pkl"),
    "accuracy": 0.972,
    "speed_ms": 0.53,
    "size_kb": 105.76,
    "training_time": "Unknown",
    "best_for": "Proven reliability",
    "languages": ["english", "arabic", "code_switched"],
    "endpoint": "/api/v1/predict/validation"
}

# ============================================================================
# All Models Registry
# ============================================================================
ALL_MODELS = {
    "svm": MODEL_1_CONFIG,
    "logistic": MODEL_2_CONFIG,
    "naive_bayes": MODEL_3_CONFIG,
    "validation": MODEL_4_CONFIG
}

# Default model (best one)
DEFAULT_MODEL = "svm"

def get_model_config(model_key: str) -> Dict:
    """Get configuration for a specific model"""
    return ALL_MODELS.get(model_key, MODEL_1_CONFIG)

def get_all_models_info() -> list:
    """Get information about all available models"""
    return [
        {
            "key": key,
            "name": config["display_name"],
            "description": config["description"],
            "accuracy": config["accuracy"],
            "speed_ms": config["speed_ms"],
            "endpoint": config["endpoint"],
            "best_for": config["best_for"]
        }
        for key, config in ALL_MODELS.items()
    ]

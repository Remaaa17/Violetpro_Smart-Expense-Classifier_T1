"""
Prediction Routes - 4 Separate APIs for 4 Models
Each API uses the SAME complete pipeline with different models
"""

from fastapi import APIRouter, HTTPException, status
from typing import Dict
import time
from datetime import datetime

from api.models import PredictRequest, PredictResponse, PredictionData
from api.routes.model_configs import get_model_config, get_all_models_info
from src.pipeline import ExpenseClassifierPipeline

# Create router
router = APIRouter()

# Initialize pipelines for each model (loaded once at startup)
pipelines: Dict[str, ExpenseClassifierPipeline] = {}

def initialize_pipelines():
    """Initialize all 4 pipelines with different models"""
    global pipelines
    
    from api.routes.model_configs import ALL_MODELS
    
    print("\n" + "="*60)
    print("Initializing 4 Model Pipelines")
    print("="*60)
    
    for key, config in ALL_MODELS.items():
        try:
            print(f"\nLoading {config['display_name']}...")
            print(f"  Model: {config['model_path']}")
            
            pipeline = ExpenseClassifierPipeline({
                'model_path': config['model_path'],
                'vectorizer_path': config['vectorizer_path'],
                'label_encoder_path': config['label_encoder_path'],
                'enable_spelling_correction': True,
                'model_type': config['name'],
                'model_accuracy': config['accuracy'],
                'model_speed_ms': config['speed_ms']
            })
            
            pipelines[key] = pipeline
            print(f"  ✓ {config['display_name']} loaded successfully")
            
        except Exception as e:
            print(f"  ✗ Failed to load {config['display_name']}: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*60)
    print(f"Successfully loaded {len(pipelines)}/4 models")
    print("="*60)

def get_pipeline(model_key: str) -> ExpenseClassifierPipeline:
    """Get pipeline for a specific model"""
    if model_key not in pipelines:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Model '{model_key}' not available. Available models: {list(pipelines.keys())}"
        )
    return pipelines[model_key]


# ============================================================================
# GENERIC PREDICTION FUNCTION
# This is the COMPLETE PIPELINE that handles ALL layers
# ============================================================================

def predict_with_model(request: PredictRequest, model_key: str) -> PredictResponse:
    """
    Complete prediction pipeline - handles all layers:
    
    LAYER 0: Query Input
    LAYER 1: Groq API Spelling Correction (with fallback)
    LAYER 2: Fallback Logic (Dictionary)
    LAYER 3: Preprocessing (Rule-based code logic)
    LAYER 4: Clean Query
    LAYER 5: Language Detection
    LAYER 6: Universal Model Prediction
    LAYER 7: Result Formatting
    
    Args:
        request: Prediction request with text and options
        model_key: Which model to use (svm, logistic, naive_bayes, validation)
    
    Returns:
        Prediction response with category, confidence, and details
    """
    
    # Get the pipeline for this model
    pipeline = get_pipeline(model_key)
    config = get_model_config(model_key)
    
    try:
        # Run through COMPLETE PIPELINE
        # This handles all layers automatically:
        # - Groq API → Fallback
        # - Preprocessing
        # - Language Detection
        # - Model Prediction
        result = pipeline.predict(
            text=request.text,
            enable_spelling=request.enable_spelling_correction
        )
        
        if not result['success']:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.get('error', 'Prediction failed')
            )
        
        # Format response
        data = result['data']
        prediction_data = PredictionData(
            category=data['category'],
            confidence=data['confidence'],
            original_text=data['original_text'],
            corrected_text=data.get('corrected_text'),
            language=data['language'],
            corrections_made=data.get('corrections_made', []),
            spelling_method=data.get('spelling_method', 'disabled'),
            top_3_predictions=data['top_3_predictions'],
            processing_time_ms=data['processing_time_ms'],
            layer_times=data['layer_times'],
            model_used=config['name'],
            model_version=str(config['accuracy']),
            api_version="1.0.0",
            timestamp=datetime.utcnow().isoformat() + 'Z'
        )
        
        return PredictResponse(
            success=True,
            data=prediction_data,
            error=None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Prediction error with {model_key}: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )


# ============================================================================
# API 1: Full Dataset Linear SVM (BEST)
# ============================================================================

@router.post(
    "/predict/svm",
    response_model=PredictResponse,
    summary="Predict with Linear SVM (Best)",
    description="Highest accuracy model (98.43%) - Universal for all languages",
    tags=["Model APIs"]
)
async def predict_svm(request: PredictRequest):
    """
    **Full Dataset Linear SVM - Best Universal Model**
    
    - **Accuracy:** 98.43% (highest)
    - **Speed:** 0.0008ms (fastest)
    - **Best for:** All languages equally
    
    **Complete Pipeline:**
    1. Groq API Spelling Correction (with fallback)
    2. Preprocessing (rule-based)
    3. Language Detection
    4. Linear SVM Model
    5. Result Formatting
    """
    return predict_with_model(request, "svm")


# ============================================================================
# API 2: Full Dataset Logistic Regression
# ============================================================================

@router.post(
    "/predict/logistic",
    response_model=PredictResponse,
    summary="Predict with Logistic Regression",
    description="Fast and accurate universal model (98.41%)",
    tags=["Model APIs"]
)
async def predict_logistic(request: PredictRequest):
    """
    **Full Dataset Logistic Regression - Fast Alternative**
    
    - **Accuracy:** 98.41%
    - **Speed:** 0.0007ms
    - **Best for:** Balanced speed/accuracy
    
    **Complete Pipeline:**
    1. Groq API Spelling Correction (with fallback)
    2. Preprocessing (rule-based)
    3. Language Detection
    4. Logistic Regression Model
    5. Result Formatting
    """
    return predict_with_model(request, "logistic")


# ============================================================================
# API 3: Full Dataset Naive Bayes
# ============================================================================

@router.post(
    "/predict/naive-bayes",
    response_model=PredictResponse,
    summary="Predict with Naive Bayes",
    description="Lightweight universal model (98.23%)",
    tags=["Model APIs"]
)
async def predict_naive_bayes(request: PredictRequest):
    """
    **Full Dataset Naive Bayes - Lightweight**
    
    - **Accuracy:** 98.23%
    - **Speed:** 0.0007ms
    - **Best for:** Very fast training
    
    **Complete Pipeline:**
    1. Groq API Spelling Correction (with fallback)
    2. Preprocessing (rule-based)
    3. Language Detection
    4. Naive Bayes Model
    5. Result Formatting
    """
    return predict_with_model(request, "naive_bayes")


# ============================================================================
# API 4: Validation Logistic Regression (Proven)
# ============================================================================

@router.post(
    "/predict/validation",
    response_model=PredictResponse,
    summary="Predict with Validation Model",
    description="Proven model with extensive testing (97.2%)",
    tags=["Model APIs"]
)
async def predict_validation(request: PredictRequest):
    """
    **Validation Logistic Regression - Proven Fallback**
    
    - **Accuracy:** 97.2%
    - **Speed:** 0.53ms
    - **Best for:** Proven reliability
    
    **Complete Pipeline:**
    1. Groq API Spelling Correction (with fallback)
    2. Preprocessing (rule-based)
    3. Language Detection
    4. Validation Logistic Regression Model
    5. Result Formatting
    """
    return predict_with_model(request, "validation")


# ============================================================================
# GENERIC API: Auto-select Best Model
# ============================================================================

@router.post(
    "/predict",
    response_model=PredictResponse,
    summary="Predict with Auto Model Selection",
    description="Automatically uses the best model (Linear SVM)",
    tags=["Prediction"]
)
async def predict_auto(request: PredictRequest):
    """
    **Auto Model Selection - Uses Best Model**
    
    Automatically uses Full Dataset Linear SVM (98.43% accuracy).
    
    **Complete Pipeline:**
    1. Groq API Spelling Correction (with fallback)
    2. Preprocessing (rule-based)
    3. Language Detection
    4. Linear SVM Model (auto-selected as best)
    5. Result Formatting
    """
    return predict_with_model(request, "svm")  # Default to best model


# ============================================================================
# Models Information Endpoint
# ============================================================================

@router.get(
    "/models/info",
    summary="Get All Models Information",
    description="Get detailed information about all 4 available models",
    tags=["Information"]
)
async def get_models_info():
    """
    Get information about all 4 available models
    
    Shows:
    - Model name and description
    - Accuracy and speed
    - API endpoint
    - Best use case
    """
    return {
        "total_models": len(pipelines),
        "models": get_all_models_info(),
        "default_model": "svm",
        "recommendation": "Use /predict/svm for best accuracy and speed"
    }


# ============================================================================
# Compare Models Endpoint
# ============================================================================

@router.post(
    "/models/compare",
    summary="Compare All Models",
    description="Run same query through all 4 models and compare results",
    tags=["Model APIs"]
)
async def compare_models(request: PredictRequest):
    """
    **Compare All 4 Models**
    
    Runs the same query through all 4 models and returns:
    - Each model's prediction
    - Confidence scores
    - Processing times
    - Comparison metrics
    """
    results = {}
    
    for key, config in get_all_models_info():
        try:
            result = predict_with_model(request, key)
            results[key] = {
                "model": config["name"],
                "category": result.data.category,
                "confidence": result.data.confidence,
                "processing_time_ms": result.data.processing_time_ms,
                "language": result.data.language
            }
        except Exception as e:
            results[key] = {
                "model": config["name"],
                "error": str(e)
            }
    
    # Find consensus
    categories = [r.get("category") for r in results.values() if "category" in r]
    consensus = max(set(categories), key=categories.count) if categories else None
    
    return {
        "query": request.text,
        "results": results,
        "consensus_category": consensus,
        "agreement_rate": categories.count(consensus) / len(categories) if categories else 0
    }

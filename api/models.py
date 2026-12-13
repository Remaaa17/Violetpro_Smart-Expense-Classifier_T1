"""
Pydantic models for request/response validation
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict
from enum import Enum
from datetime import datetime


class LanguageType(str, Enum):
    """Supported language types"""
    ENGLISH = "english"
    ARABIC = "arabic"
    CODE_SWITCHED = "code_switched"
    AUTO = "auto"


class PredictRequest(BaseModel):
    """Request model for single prediction"""
    text: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Transaction text to classify",
        example="دفعت فلوس في McDonald's"
    )
    enable_spelling_correction: Optional[bool] = Field(
        False,
        description="Enable AI-powered spelling correction"
    )
    language: Optional[LanguageType] = Field(
        LanguageType.AUTO,
        description="Language hint (auto-detected if not specified)"
    )
    
    @validator('text')
    def text_not_empty(cls, v):
        """Validate text is not empty after stripping"""
        if not v or not v.strip():
            raise ValueError('Text cannot be empty')
        return v.strip()
    
    class Config:
        schema_extra = {
            "example": {
                "text": "دفعت فلوس في McDonald's",
                "enable_spelling_correction": True,
                "language": "auto"
            }
        }


class CategoryPrediction(BaseModel):
    """Single category prediction with confidence"""
    category: str = Field(..., description="Predicted category name")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Prediction confidence (0-1)")
    
    class Config:
        schema_extra = {
            "example": {
                "category": "Food & Dining",
                "confidence": 0.997
            }
        }


class PredictionData(BaseModel):
    """Prediction result data"""
    category: str = Field(..., description="Primary predicted category")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Prediction confidence")
    original_text: str = Field(..., description="Original input text")
    corrected_text: Optional[str] = Field(None, description="Text after spelling correction")
    language: str = Field(..., description="Detected language type")
    corrections_made: List[str] = Field(default_factory=list, description="List of spelling corrections")
    spelling_method: str = Field(..., description="Spelling correction method used")
    top_3_predictions: List[CategoryPrediction] = Field(..., description="Top 3 category predictions")
    processing_time_ms: float = Field(..., description="Total processing time in milliseconds")
    layer_times: Dict[str, float] = Field(..., description="Time breakdown by processing layer")
    model_used: str = Field(default="logistic_regression", description="Model name used for prediction")
    model_version: str = Field(default="1.0.0", description="Model version")
    api_version: str = Field(default="1.0.0", description="API version")
    timestamp: str = Field(..., description="Prediction timestamp (ISO 8601)")
    routed: bool = Field(default=False, description="True if routed to language-specific model")
    route_reason: str = Field(default="", description="Why routing occurred or did not occur")


class PredictResponse(BaseModel):
    """Response model for single prediction"""
    success: bool = Field(..., description="Whether the request was successful")
    data: Optional[PredictionData] = Field(None, description="Prediction data (if successful)")
    error: Optional[str] = Field(None, description="Error message (if failed)")
    
    class Config:
        schema_extra = {
            "example": {
                "success": True,
                "data": {
                    "category": "Food & Dining",
                    "confidence": 0.997,
                    "original_text": "دفعت فلوس في McDonald's",
                    "corrected_text": "دفعت فلوس في McDonald's",
                    "language": "code_switched",
                    "corrections_made": [],
                    "spelling_method": "ai",
                    "top_3_predictions": [
                        {"category": "Food & Dining", "confidence": 0.997},
                        {"category": "Shopping & Retail", "confidence": 0.0025},
                        {"category": "Transportation", "confidence": 0.0005}
                    ],
                    "processing_time_ms": 186.88,
                    "layer_times": {
                        "validation": 0.05,
                        "spelling_correction": 185.00,
                        "preprocessing": 0.10,
                        "feature_extraction": 1.20,
                        "model_inference": 0.53
                    },
                    "model_used": "logistic_regression",
                    "model_version": "1.0.0",
                    "api_version": "1.0.0",
                    "timestamp": "2026-12-07T22:30:45.123Z"
                },
                "error": None
            }
        }


class BatchTransaction(BaseModel):
    """Single transaction in batch request"""
    id: Optional[str] = Field(None, description="Transaction ID (optional)")
    text: str = Field(..., min_length=1, max_length=500, description="Transaction text")
    
    @validator('text')
    def text_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Text cannot be empty')
        return v.strip()


class BatchPredictRequest(BaseModel):
    """Request model for batch prediction"""
    transactions: List[BatchTransaction] = Field(
        ...,
        min_items=1,
        max_items=100,
        description="List of transactions (max 100)"
    )
    enable_spelling_correction: Optional[bool] = Field(
        False,
        description="Enable spelling correction for all transactions"
    )
    
    class Config:
        schema_extra = {
            "example": {
                "transactions": [
                    {"id": "txn_001", "text": "paid for uber ride"},
                    {"id": "txn_002", "text": "دفعت electricity bill"},
                    {"id": "txn_003", "text": "bought groceries"}
                ],
                "enable_spelling_correction": False
            }
        }


class BatchPredictionResult(BaseModel):
    """Single result in batch prediction"""
    id: Optional[str] = Field(None, description="Transaction ID")
    category: str = Field(..., description="Predicted category")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Prediction confidence")
    language: str = Field(..., description="Detected language")
    processing_time_ms: float = Field(..., description="Processing time for this transaction")


class BatchPredictResponse(BaseModel):
    """Response model for batch prediction"""
    success: bool = Field(..., description="Whether the request was successful")
    data: Optional[Dict] = Field(None, description="Batch prediction data")
    error: Optional[str] = Field(None, description="Error message (if failed)")
    
    class Config:
        schema_extra = {
            "example": {
                "success": True,
                "data": {
                    "results": [
                        {
                            "id": "txn_001",
                            "category": "Transportation",
                            "confidence": 0.998,
                            "language": "english",
                            "processing_time_ms": 2.15
                        },
                        {
                            "id": "txn_002",
                            "category": "Utilities & Services",
                            "confidence": 0.920,
                            "language": "code_switched",
                            "processing_time_ms": 2.08
                        },
                        {
                            "id": "txn_003",
                            "category": "Shopping & Retail",
                            "confidence": 0.985,
                            "language": "english",
                            "processing_time_ms": 2.12
                        }
                    ],
                    "total_processed": 3,
                    "total_time_ms": 6.35,
                    "avg_time_per_transaction_ms": 2.12
                },
                "error": None
            }
        }


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="API status")
    api_version: str = Field(..., description="API version")
    models_loaded: bool = Field(..., description="Whether ML models are loaded")
    uptime_seconds: float = Field(..., description="API uptime in seconds")
    total_requests: int = Field(..., description="Total requests processed")
    avg_response_time_ms: float = Field(..., description="Average response time")
    
    class Config:
        schema_extra = {
            "example": {
                "status": "healthy",
                "api_version": "1.0.0",
                "models_loaded": True,
                "uptime_seconds": 3600.5,
                "total_requests": 15423,
                "avg_response_time_ms": 2.15
            }
        }


class CategoryInfo(BaseModel):
    """Category information"""
    name: str = Field(..., description="Category name")
    description: Optional[str] = Field(None, description="Category description")


class CategoriesResponse(BaseModel):
    """Categories list response"""
    categories: List[str] = Field(..., description="List of available categories")
    total: int = Field(..., description="Total number of categories")
    
    class Config:
        schema_extra = {
            "example": {
                "categories": [
                    "Food & Dining",
                    "Shopping & Retail",
                    "Transportation",
                    "Utilities & Services",
                    "Entertainment & Recreation",
                    "Healthcare & Medical",
                    "Income"
                ],
                "total": 7
            }
        }


class ModelInfo(BaseModel):
    """Model information"""
    name: str = Field(..., description="Model name")
    version: str = Field(..., description="Model version")
    accuracy: float = Field(..., description="Model accuracy")
    size_kb: float = Field(..., description="Model size in KB")
    avg_inference_time_ms: float = Field(..., description="Average inference time")


class ModelsResponse(BaseModel):
    """Models information response"""
    models: List[ModelInfo] = Field(..., description="List of available models")
    active_model: str = Field(..., description="Currently active model")
    
    class Config:
        schema_extra = {
            "example": {
                "models": [
                    {
                        "name": "logistic_regression",
                        "version": "1.0.0",
                        "accuracy": 0.972,
                        "size_kb": 105.76,
                        "avg_inference_time_ms": 0.53
                    }
                ],
                "active_model": "logistic_regression"
            }
        }


class ErrorResponse(BaseModel):
    """Error response"""
    success: bool = Field(False, description="Always False for errors")
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
    
    class Config:
        schema_extra = {
            "example": {
                "success": False,
                "error": "Invalid input",
                "detail": "Text cannot be empty"
            }
        }

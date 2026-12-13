"""
FastAPI Main Application
Smart Expense Classifier API
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, HTTPException, Request, status, Depends, Security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import APIKeyHeader
from contextlib import asynccontextmanager
import time
import secrets as _secrets
from datetime import datetime

from api.config import settings
from api.models import (
    PredictRequest, PredictResponse, PredictionData,
    BatchPredictRequest, BatchPredictResponse, BatchPredictionResult,
    HealthResponse, CategoriesResponse, ModelsResponse, ModelInfo,
    ErrorResponse
)
from src.pipeline import ExpenseClassifierPipeline

# Global variables
pipeline = None
start_time = None
request_count = 0
total_response_time = 0.0


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle management - startup and shutdown"""
    global pipeline, start_time
    
    # Startup
    print("=" * 60)
    print("Starting Smart Expense Classifier API")
    print("=" * 60)
    
    # Validate configuration
    try:
        settings.validate()
        print(f"✓ Configuration validated")
    except Exception as e:
        print(f"✗ Configuration error: {e}")
        raise
    
    # Initialize pipeline
    try:
        print(f"Loading models from: {settings.MODELS_DIR}")
        
        config = {
            'model_path': str(settings.MODEL_PATH),
            'vectorizer_path': str(settings.VECTORIZER_PATH),
            'label_encoder_path': str(settings.LABEL_ENCODER_PATH),
            'enable_spelling_correction': settings.ENABLE_SPELLING_CORRECTION,
            'groq_api_key': settings.GROQ_API_KEY
        }
        
        pipeline = ExpenseClassifierPipeline(config)
        print(f"✓ Pipeline initialized successfully")
        
        # Test prediction
        test_result = pipeline.predict("test transaction", enable_spelling=False)
        if test_result['success']:
            print(f"✓ Test prediction successful")
        else:
            print(f"⚠ Test prediction failed: {test_result.get('error')}")
        
    except Exception as e:
        print(f"✗ Failed to initialize pipeline: {e}")
        import traceback
        traceback.print_exc()
        raise
    
    start_time = time.time()
    
    print("=" * 60)
    print(f"API started successfully on http://{settings.HOST}:{settings.PORT}")
    print(f"Documentation: http://{settings.HOST}:{settings.PORT}/docs")
    print("=" * 60)
    
    yield
    
    # Shutdown
    print("\nShutting down API...")
    print(f"Total requests processed: {request_count}")
    if request_count > 0:
        avg_time = total_response_time / request_count
        print(f"Average response time: {avg_time:.2f}ms")


# Create FastAPI app
app = FastAPI(
    title=settings.API_TITLE,
    description=settings.API_DESCRIPTION,
    version=settings.API_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# API Key security - protect all endpoints
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def require_api_key(api_key: str = Security(api_key_header)):
    """
    Require X-API-Key header when APP_API_KEY / API_KEYS is configured.
    If no keys are configured, the API runs open (local development).
    """
    if not settings.API_KEYS:
        return None
    if not api_key or api_key not in settings.API_KEYS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key. Send it as X-API-Key header."
        )
    return api_key


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add processing time header to all responses"""
    global request_count, total_response_time
    
    start = time.time()
    response = await call_next(request)
    process_time = (time.time() - start) * 1000  # Convert to ms
    
    response.headers["X-Process-Time"] = f"{process_time:.2f}ms"
    
    # Update statistics
    request_count += 1
    total_response_time += process_time
    
    return response


# Exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail,
            "detail": None
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    print(f"Unexpected error: {exc}")
    import traceback
    traceback.print_exc()
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": "Internal server error",
            "detail": str(exc) if settings.LOG_LEVEL == "DEBUG" else None
        }
    )


# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint - API information"""
    return {
        "name": settings.API_TITLE,
        "version": settings.API_VERSION,
        "description": settings.API_DESCRIPTION,
        "docs": "/docs",
        "health": "/api/v1/health",
        "predict": "/api/v1/predict"
    }


# Health check endpoint
@app.get(
    "/api/v1/health",
    response_model=HealthResponse,
    tags=["Health"],
    summary="Health check",
    description="Check API health status and get statistics"
)
async def health_check():
    """Health check endpoint"""
    uptime = time.time() - start_time if start_time else 0
    avg_response_time = total_response_time / request_count if request_count > 0 else 0
    
    return HealthResponse(
        status="healthy",
        api_version=settings.API_VERSION,
        models_loaded=pipeline is not None,
        uptime_seconds=round(uptime, 2),
        total_requests=request_count,
        avg_response_time_ms=round(avg_response_time, 2)
    )


# Helper function for prediction (reusable)
async def _predict_with_pipeline(request: PredictRequest, model_name: str = "default"):
    """Common prediction logic"""
    try:
        result = pipeline.predict(
            text=request.text,
            enable_spelling=request.enable_spelling_correction
        )
        
        if not result['success']:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.get('error', 'Prediction failed')
            )
        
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
            model_used=f"{model_name}_model",
            model_version=data.get('model_version', '1.0.0'),
            api_version=settings.API_VERSION,
            timestamp=datetime.utcnow().isoformat() + 'Z',
            routed=data.get('routed', False),
            route_reason=data.get('route_reason', '')
        )
        
        return PredictResponse(success=True, data=prediction_data, error=None)
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Prediction error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )


# API 1: Default prediction
@app.post("/api/v1/predict", response_model=PredictResponse, tags=["Prediction"], dependencies=[Depends(require_api_key)])
async def predict(request: PredictRequest):
    """Default prediction — universal model, auto-detects language"""
    return await _predict_with_pipeline(request, "universal")


# API 2: English-optimized
@app.post("/api/v1/predict/english", response_model=PredictResponse, tags=["Prediction"], dependencies=[Depends(require_api_key)])
async def predict_english(request: PredictRequest):
    """English-optimized endpoint"""
    return await _predict_with_pipeline(request, "english")


# API 3: Arabic-optimized
@app.post("/api/v1/predict/arabic", response_model=PredictResponse, tags=["Prediction"], dependencies=[Depends(require_api_key)])
async def predict_arabic(request: PredictRequest):
    """Arabic-optimized endpoint"""
    return await _predict_with_pipeline(request, "arabic")


# API 4: Code-switching optimized
@app.post("/api/v1/predict/mixed", response_model=PredictResponse, tags=["Prediction"], dependencies=[Depends(require_api_key)])
async def predict_mixed(request: PredictRequest):
    """Mixed Arabic-English (code-switched) endpoint"""
    return await _predict_with_pipeline(request, "mixed")


# API 5: Multi-expense — splits input and classifies each expense separately
@app.post(
    "/api/v1/predict/multi",
    tags=["Prediction"],
    dependencies=[Depends(require_api_key)],
    summary="Classify multiple expenses in one sentence",
    description="Splits input on Arabic/English conjunctions and classifies each expense independently"
)
async def predict_multi(request: PredictRequest):
    """
    Handle a query containing multiple expenses.

    Example input:
      'bought coffee and paid uber and electricity bill'
      'اشتريت من ستاربكس وركبت أوبر ودفعت فاتورة النت'
      'دفعت KFC وبعدين ركبت Uber, then paid Netflix'

    Returns a list of predictions, one per detected expense.
    """
    try:
        result = pipeline.predict_multi(
            text=request.text,
            enable_spelling=request.enable_spelling_correction
        )

        if not result.get('success'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.get('error', 'Multi prediction failed')
            )

        return {
            "success"                 : True,
            "is_multi"                : result['is_multi'],
            "count"                   : result['count'],
            "expenses"                : result['expenses'],
            "total_processing_time_ms": result['total_processing_time_ms'],
            "timestamp"               : datetime.utcnow().isoformat() + 'Z'
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Multi prediction failed: {str(e)}"
        )


# Batch predict endpoint
@app.post(
    "/api/v1/predict/batch",
    response_model=BatchPredictResponse,
    tags=["Prediction"],
    dependencies=[Depends(require_api_key)],
    summary="Classify multiple transactions",
    description="Classify multiple transactions in a single request (max 100)"
)
async def predict_batch(request: BatchPredictRequest):
    """
    Classify multiple transactions in batch.
    
    - **transactions**: List of transactions (max 100)
    - **enable_spelling_correction**: Enable spelling correction for all
    
    Returns predictions for all transactions with timing information.
    """
    try:
        start = time.time()
        results = []
        
        for txn in request.transactions:
            # Predict each transaction
            result = pipeline.predict(
                text=txn.text,
                enable_spelling=request.enable_spelling_correction
            )
            
            if result['success']:
                data = result['data']
                results.append(
                    BatchPredictionResult(
                        id=txn.id,
                        category=data['category'],
                        confidence=data['confidence'],
                        language=data['language'],
                        processing_time_ms=data['processing_time_ms']
                    )
                )
            else:
                # Handle individual failure
                results.append(
                    BatchPredictionResult(
                        id=txn.id,
                        category="Error",
                        confidence=0.0,
                        language="unknown",
                        processing_time_ms=0.0
                    )
                )
        
        total_time = (time.time() - start) * 1000
        avg_time = total_time / len(results) if results else 0
        
        return BatchPredictResponse(
            success=True,
            data={
                "results": [r.dict() for r in results],
                "total_processed": len(results),
                "total_time_ms": round(total_time, 2),
                "avg_time_per_transaction_ms": round(avg_time, 2)
            },
            error=None
        )
        
    except Exception as e:
        print(f"Batch prediction error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Batch prediction failed: {str(e)}"
        )


# Categories endpoint
@app.get(
    "/api/v1/categories",
    response_model=CategoriesResponse,
    tags=["Information"],
    summary="Get available categories",
    description="Get list of all available expense categories"
)
async def get_categories():
    """Get list of all available expense categories"""
    try:
        categories = pipeline.model.categories.tolist()
        
        return CategoriesResponse(
            categories=categories,
            total=len(categories)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get categories: {str(e)}"
        )


# Models endpoint
@app.get(
    "/api/v1/models",
    response_model=ModelsResponse,
    tags=["Information"],
    summary="Get model information",
    description="Get information about the active universal model"
)
async def get_models():
    """Get information about the active universal model"""
    model_info = ModelInfo(
        name="universal_logistic_regression",
        version="2.0.0",
        accuracy=0.9986,
        size_kb=782.2,
        avg_inference_time_ms=1.116
    )
    return ModelsResponse(
        models=[model_info],
        active_model="universal_logistic_regression"
    )


# Run the application
if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "api.main:app",
        host=settings.HOST,
        port=settings.PORT,
        workers=settings.WORKERS,
        reload=settings.RELOAD,
        log_level=settings.LOG_LEVEL.lower()
    )

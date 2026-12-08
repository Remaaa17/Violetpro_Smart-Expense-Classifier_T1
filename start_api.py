"""
Startup script for Smart Expense Classifier API
"""

import os
import sys
import subprocess
from pathlib import Path

def check_dependencies():
    """Check if required packages are installed"""
    required = ['fastapi', 'uvicorn', 'pydantic', 'joblib', 'sklearn', 'groq']
    missing = []
    
    for package in required:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print("Missing dependencies:")
        for pkg in missing:
            print(f"  - {pkg}")
        print("\nInstall with:")
        print(f"  python -m pip install {' '.join(missing)}")
        return False
    
    return True

def check_model_files():
    """Check if model files exist"""
    base_dir = Path(__file__).parent
    models_dir = base_dir / "models" / "validation_models"
    
    required_files = [
        "logistic_regression.pkl",
        "tfidf_vectorizer.pkl",
        "label_encoder.pkl"
    ]
    
    missing = []
    for file in required_files:
        if not (models_dir / file).exists():
            missing.append(str(models_dir / file))
    
    if missing:
        print("Missing model files:")
        for file in missing:
            print(f"  - {file}")
        return False
    
    return True

def check_env_file():
    """Check if .env file exists"""
    env_file = Path(__file__).parent / ".env"
    
    if not env_file.exists():
        print("Warning: .env file not found")
        print("Creating from .env.example...")
        
        example_file = Path(__file__).parent / ".env.example"
        if example_file.exists():
            import shutil
            shutil.copy(example_file, env_file)
            print("Created .env file. Please update GROQ_API_KEY if needed.")
        else:
            print("Error: .env.example not found")
            return False
    
    return True

def start_api(port=8000, reload=False):
    """Start the FastAPI server"""
    cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "api.main:app",
        "--host", "0.0.0.0",
        "--port", str(port)
    ]
    
    if reload:
        cmd.append("--reload")
    
    print("=" * 60)
    print("Starting Smart Expense Classifier API")
    print("=" * 60)
    print(f"Server: http://localhost:{port}")
    print(f"Docs: http://localhost:{port}/docs")
    print(f"Demo: file://{Path(__file__).parent}/demo.html")
    print("=" * 60)
    print("\nPress Ctrl+C to stop\n")
    
    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\n\nShutting down...")

def main():
    """Main function"""
    print("Smart Expense Classifier API - Startup")
    print("=" * 60)
    
    # Check dependencies
    print("\n1. Checking dependencies...")
    if not check_dependencies():
        sys.exit(1)
    print("   ✓ All dependencies installed")
    
    # Check model files
    print("\n2. Checking model files...")
    if not check_model_files():
        sys.exit(1)
    print("   ✓ All model files found")
    
    # Check .env file
    print("\n3. Checking configuration...")
    if not check_env_file():
        sys.exit(1)
    print("   ✓ Configuration ready")
    
    # Parse arguments
    import argparse
    parser = argparse.ArgumentParser(description="Start the API server")
    parser.add_argument("--port", type=int, default=8000, help="Port to run on (default: 8000)")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload for development")
    args = parser.parse_args()
    
    # Start API
    print("\n4. Starting API server...")
    start_api(port=args.port, reload=args.reload)

if __name__ == "__main__":
    main()

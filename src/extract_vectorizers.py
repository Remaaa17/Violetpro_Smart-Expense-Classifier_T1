"""
Extract TF-IDF vectorizers from trained pipeline models and save separately.
This is needed for TFLite export.
"""

import joblib
import os

def extract_vectorizer_from_pipeline(model_path, output_path, model_name):
    """Extract vectorizer from sklearn pipeline and save separately."""
    print(f"\n{'='*70}")
    print(f"Extracting vectorizer from: {model_name}")
    print(f"{'='*70}")
    
    if not os.path.exists(model_path):
        print(f"[ERROR] Model not found: {model_path}")
        return False
    
    try:
        # Load the pipeline
        pipeline = joblib.load(model_path)
        print(f"[INFO] Loaded pipeline from: {model_path}")
        
        # Extract the vectorizer (first step in pipeline)
        if hasattr(pipeline, 'named_steps'):
            vectorizer = pipeline.named_steps['tfidf']
            print(f"[INFO] Extracted TF-IDF vectorizer")
            print(f"       Vocabulary size: {len(vectorizer.vocabulary_)}")
            print(f"       Max features: {vectorizer.max_features}")
            print(f"       ngram_range: {vectorizer.ngram_range}")
        else:
            print(f"[ERROR] Model is not a pipeline")
            return False
        
        # Save the vectorizer
        joblib.dump(vectorizer, output_path)
        print(f"[SUCCESS] Saved vectorizer to: {output_path}")
        
        # Verify the saved file
        test_load = joblib.load(output_path)
        print(f"[VERIFIED] Vectorizer can be loaded successfully")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Failed to extract vectorizer: {e}")
        return False

def main():
    print("="*70)
    print("EXTRACTING TF-IDF VECTORIZERS FROM TRAINED MODELS")
    print("="*70)
    
    # Define model paths
    models = [
        {
            'name': 'English Model',
            'model_path': 'models/final_expense_classifier.joblib',
            'vectorizer_path': 'models/tfidf_vectorizer.joblib'
        },
        {
            'name': 'Arabic Model',
            'model_path': 'models/arabic_expense_classifier.joblib',
            'vectorizer_path': 'models/arabic_tfidf_vectorizer.joblib'
        }
    ]
    
    results = []
    for model_info in models:
        success = extract_vectorizer_from_pipeline(
            model_info['model_path'],
            model_info['vectorizer_path'],
            model_info['name']
        )
        results.append((model_info['name'], success))
    
    # Summary
    print(f"\n{'='*70}")
    print("EXTRACTION SUMMARY")
    print(f"{'='*70}")
    for name, success in results:
        status = "✅ SUCCESS" if success else "❌ FAILED"
        print(f"{status} - {name}")
    
    all_success = all(success for _, success in results)
    if all_success:
        print(f"\n{'='*70}")
        print("✅ ALL VECTORIZERS EXTRACTED SUCCESSFULLY!")
        print("You can now run: python src/export_to_tflite.py")
        print(f"{'='*70}")
    else:
        print(f"\n{'='*70}")
        print("❌ SOME EXTRACTIONS FAILED")
        print("Please check the errors above")
        print(f"{'='*70}")

if __name__ == "__main__":
    main()

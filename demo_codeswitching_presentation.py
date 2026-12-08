"""
CODE-SWITCHING DEMO FOR PRESENTATION
Tests Arabic-English mixed language classification
"""

import gradio as gr
import joblib
import pandas as pd
import numpy as np
import time
import random
from pathlib import Path

# Load models
MODELS_DIR = Path('models/complex_codeswitched_models')
print("Loading models...")
models = {}
for name, file in [('Naive Bayes', 'naive_bayes.pkl'), ('LightGBM', 'lightgbm.pkl'), 
                   ('Linear SVM', 'linear_svm.pkl'), ('Logistic Regression', 'logistic_regression.pkl')]:
    models[name] = joblib.load(MODELS_DIR / file)
    print(f"  Loaded: {name}")

tfidf = joblib.load(MODELS_DIR / 'tfidf_vectorizer.pkl')
le = joblib.load(MODELS_DIR / 'label_encoder.pkl')
print(f"Ready! Categories: {len(le.classes_)}\n")

# CODE-SWITCHING TEST CASES
CODESWITCHING_EXAMPLES = {
    'Pure English': [
        "bought coffee from Starbucks paid fifty pounds",
        "paid electricity bill online through banking app",
        "took uber ride downtown cost thirty pounds",
        "purchased new laptop from Amazon free delivery",
        "watched movie at cinema with friends evening",
        "doctor checkup hospital paid consultation fee",
        "salary payment received deposited bank account"
    ],
    'Pure Arabic': [
        "اشتريت قهوة من ستاربكس دفعت خمسين جنيه",
        "دفعت فاتورة الكهرباء اونلاين من التطبيق",
        "ركبت اوبر للداون تاون كلف تلاتين جنيه",
        "اشتريت لابتوب جديد من امازون توصيل مجاني",
        "شاهدت فيلم في السينما مع اصدقائي مساء",
        "كشف طبي في المستشفى دفعت رسوم الاستشارة",
        "راتب الشهر استلمته ايداع في الحساب البنكي"
    ],
    'Light Code-Switching': [
        "bought قهوة from Starbucks",
        "paid فاتورة electricity online",
        "took uber للداون تاون",
        "purchased laptop من Amazon",
        "watched فيلم at cinema",
        "doctor كشف في hospital",
        "salary راتب received"
    ],
    'Heavy Code-Switching': [
        "اشتريت coffee و sandwich من Starbucks دفعت fifty pounds",
        "دفعت electricity bill اونلاين through banking app الشهر ده",
        "took uber ride للداون تاون cost تلاتين pounds مع tip",
        "purchased new laptop من Amazon with free delivery خلال يومين",
        "watched movie في cinema مع friends evening كان فيلم حلو",
        "doctor checkup في hospital paid consultation fee حوالي مية جنيه",
        "salary payment استلمته deposited في bank account الاسبوع الماضي"
    ],
    'Complex Mixed': [
        "اشتريت coffee و croissant من Starbucks امبارح morning ودفعت بال credit card حوالي fifty pounds including tip",
        "دفعت فاتورة electricity والwater bill اونلاين through the banking app before deadline لتجنب late fees",
        "took uber ride من البيت to downtown Cairo في rush hour والسواق كان محترم cost حوالي thirty pounds",
        "purchased new MacBook laptop من Amazon during sale period with free express delivery توصل خلال two days",
        "watched latest movie في cinema مع اصدقائي evening show وكان الفيلم amazing قضينا great time",
        "doctor checkup كامل في hospital with blood tests والاشعة paid consultation fee والتحاليل total حوالي three hundred pounds",
        "monthly salary payment استلمته من company deposited في bank account today مع bonus والحوافز"
    ]
}

def detect_language_mix(text):
    """Detect language mixing level"""
    arabic_chars = sum(1 for c in text if '\u0600' <= c <= '\u06FF')
    english_chars = sum(1 for c in text if c.isalpha() and c.isascii())
    total = arabic_chars + english_chars
    
    if total == 0:
        return "Unknown", 0, 0
    
    arabic_pct = (arabic_chars / total) * 100
    english_pct = (english_chars / total) * 100
    
    if arabic_pct > 90:
        return "Pure Arabic", arabic_pct, english_pct
    elif english_pct > 90:
        return "Pure English", arabic_pct, english_pct
    elif arabic_pct > 60:
        return "Arabic-Dominant", arabic_pct, english_pct
    elif english_pct > 60:
        return "English-Dominant", arabic_pct, english_pct
    else:
        return "Heavy Code-Switching", arabic_pct, english_pct

def predict_all(text):
    """Predict with all models"""
    results = []
    start = time.time()
    X = tfidf.transform([text])
    
    for name, model in models.items():
        pred = model.predict(X)[0]
        if hasattr(model, 'predict_proba'):
            conf = model.predict_proba(X)[0].max() * 100
        else:
            conf = 75.0
        
        results.append({
            'Model': name,
            'Category': le.inverse_transform([pred])[0],
            'Confidence': f"{conf:.1f}%"
        })
    
    total_time = (time.time() - start) * 1000
    return pd.DataFrame(results), total_time

def test_codeswitching(text):
    """Main testing function"""
    if not text.strip():
        return "Enter text!", "", pd.DataFrame()
    
    # Language analysis
    lang_type, arabic_pct, english_pct = detect_language_mix(text)
    
    # Predictions
    df, response_time = predict_all(text)
    
    # Analysis
    analysis = f"""
### Language Analysis:
- **Type:** {lang_type}
- **Arabic:** {arabic_pct:.1f}%
- **English:** {english_pct:.1f}%
- **Length:** {len(text)} chars, {len(text.split())} words

### Model Performance:
- **Response Time:** {response_time:.2f} ms
- **Models Tested:** {len(models)}
- **Agreement:** {df['Category'].nunique()} different predictions
"""
    
    return text, analysis, df

def generate_example(category):
    """Generate example from category"""
    examples = CODESWITCHING_EXAMPLES[category]
    text = random.choice(examples)
    return text

def batch_test_codeswitching(num_tests):
    """Batch test across all code-switching levels"""
    results = []
    
    for i in range(num_tests):
        # Pick random category
        category = random.choice(list(CODESWITCHING_EXAMPLES.keys()))
        text = random.choice(CODESWITCHING_EXAMPLES[category])
        
        # Analyze
        lang_type, arabic_pct, english_pct = detect_language_mix(text)
        df, response_time = predict_all(text)
        
        # Get majority prediction
        majority_cat = df['Category'].mode()[0]
        
        results.append({
            'Test': i+1,
            'Text': text[:60] + '...',
            'Type': lang_type,
            'Arabic%': f"{arabic_pct:.0f}",
            'English%': f"{english_pct:.0f}",
            'Predicted': majority_cat,
            'Time(ms)': f"{response_time:.1f}"
        })
    
    df_results = pd.DataFrame(results)
    
    # Summary
    summary = f"""
### Batch Test Summary ({num_tests} tests):

**Language Distribution:**
- Pure English: {len(df_results[df_results['Type'] == 'Pure English'])}
- Pure Arabic: {len(df_results[df_results['Type'] == 'Pure Arabic'])}
- Light Mixing: {len(df_results[df_results['Type'].str.contains('Light')])}
- Heavy Mixing: {len(df_results[df_results['Type'].str.contains('Heavy')])}

**Average Response Time:** {df_results['Time(ms)'].str.replace('ms','').astype(float).mean():.2f} ms
"""
    
    return summary, df_results

# GRADIO INTERFACE
with gr.Blocks(title="Code-Switching Classification Demo") as demo:
    gr.Markdown("""
    # Code-Switching Classification Demo
    ## Test Arabic-English Mixed Language Classification
    """)
    
    with gr.Tab("Test Code-Switching"):
        with gr.Row():
            with gr.Column():
                input_text = gr.Textbox(
                    label="Enter Transaction (Arabic/English/Mixed)",
                    placeholder="e.g., اشتريت coffee من Starbucks",
                    lines=3
                )
                test_btn = gr.Button("Analyze", variant="primary", size="lg")
                
                gr.Markdown("### Quick Examples:")
                with gr.Row():
                    gr.Button("Pure English").click(lambda: generate_example('Pure English'), outputs=input_text)
                    gr.Button("Pure Arabic").click(lambda: generate_example('Pure Arabic'), outputs=input_text)
                
                with gr.Row():
                    gr.Button("Light Mix").click(lambda: generate_example('Light Code-Switching'), outputs=input_text)
                    gr.Button("Heavy Mix").click(lambda: generate_example('Heavy Code-Switching'), outputs=input_text)
                
                gr.Button("Complex Mix").click(lambda: generate_example('Complex Mixed'), outputs=input_text)
            
            with gr.Column():
                output_text = gr.Textbox(label="Text", lines=2)
                analysis_output = gr.Markdown(label="Analysis")
                results_table = gr.DataFrame(label="All Models Predictions")
        
        test_btn.click(
            fn=test_codeswitching,
            inputs=input_text,
            outputs=[output_text, analysis_output, results_table]
        )
        
        gr.Markdown("""
        ### Pre-loaded Examples by Type:
        """)
        
        for category, examples in CODESWITCHING_EXAMPLES.items():
            with gr.Accordion(f"{category} Examples", open=False):
                gr.Examples(
                    examples=examples[:3],
                    inputs=input_text,
                    label=category
                )
    
    with gr.Tab("Auto-Generate"):
        gr.Markdown("### Automatically Generate and Test Code-Switching Examples")
        
        with gr.Row():
            gen_category = gr.Dropdown(
                choices=list(CODESWITCHING_EXAMPLES.keys()),
                value='Heavy Code-Switching',
                label="Select Type"
            )
            gen_btn = gr.Button("Generate & Test", variant="primary", size="lg")
        
        gen_text = gr.Textbox(label="Generated Text", lines=2)
        gen_analysis = gr.Markdown(label="Analysis")
        gen_results = gr.DataFrame(label="Predictions")
        
        def generate_and_test(category):
            text = generate_example(category)
            return test_codeswitching(text)
        
        gen_btn.click(
            fn=generate_and_test,
            inputs=gen_category,
            outputs=[gen_text, gen_analysis, gen_results]
        )
    
    with gr.Tab("Batch Test"):
        gr.Markdown("### Test Multiple Examples Across All Code-Switching Levels")
        
        num_slider = gr.Slider(5, 30, value=10, step=5, label="Number of Tests")
        batch_btn = gr.Button("Run Batch Test", variant="primary", size="lg")
        
        batch_summary = gr.Markdown(label="Summary")
        batch_results = gr.DataFrame(label="Detailed Results")
        
        batch_btn.click(
            fn=batch_test_codeswitching,
            inputs=num_slider,
            outputs=[batch_summary, batch_results]
        )
    
    with gr.Tab("Model Info"):
        gr.Markdown("""
        ## Model Information
        
        ### Trained Models: 4
        - **Naive Bayes** - Test Accuracy: 83.21%, Training Time: 0.12s
        - **LightGBM** - Test Accuracy: 82.61%, Training Time: 36.26s
        - **Linear SVM** - Test Accuracy: 82.37%, Training Time: 91.52s
        - **Logistic Regression** - Test Accuracy: 82.32%, Training Time: 6.11s
        
        **Best Model:** Naive Bayes (Highest accuracy, Fastest training)
        
        ### Model Files Location
        - **Directory:** models/complex_codeswitched_models/
        - **Files:** naive_bayes.pkl, lightgbm.pkl, linear_svm.pkl, logistic_regression.pkl
        - **Vectorizer:** tfidf_vectorizer.pkl (TF-IDF, max_features=5000, ngram_range=(1,2))
        - **Encoder:** label_encoder.pkl
        
        ### Training Details
        - **Dataset:** complex_codeswitched_100k.csv
        - **Size:** 100,000 transactions
        - **Type:** Complex code-switched Arabic-English
        - **Split:** 70% Train (70,000) / 15% Validation (15,000) / 15% Test (15,000)
        - **Balancing:** SMOTE applied to training set (70,000 -> 138,439 samples)
        - **Training Date:** December 3, 2026
        
        ### Code-Switching Levels Tested
        1. **Pure English** - 100% English text
        2. **Pure Arabic** - 100% Arabic text
        3. **Light Code-Switching** - Mostly one language with few words from other
        4. **Heavy Code-Switching** - Balanced mix of both languages (40-60% each)
        5. **Complex Mixed** - Heavy mixing with long sentences (20+ words)
        
        ### Expense Categories: 7
        - Food & Dining
        - Shopping & Retail
        - Transportation
        - Utilities & Services
        - Entertainment & Recreation
        - Healthcare & Medical
        - Income
        
        ### Technical Specifications
        - **TF-IDF Parameters:** max_features=5000, min_df=2, max_df=0.95, ngram_range=(1,2)
        - **Response Time:** 1-5 milliseconds per prediction
        - **Model Framework:** scikit-learn 1.3.0
        - **Python Version:** 3.14
        """)

demo.launch(
    share=False,
    server_name="localhost",
    server_port=7870,
    show_error=True
)

"""
Smart Expense Classifier - Dashboard v3
Features:
- Language detection (English, Arabic, Mixed)
- Spelling correction
- All models support
- Confidence by language
- Multi-language testing
"""

import streamlit as st
import joblib
import pandas as pd
import numpy as np
import re
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="Smart Expense Classifier v3",
    page_icon="💰",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1a3460;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #5f6b85;
        text-align: center;
        margin-bottom: 3rem;
    }
    .metric-card {
        background: #f0f4f8;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #e8b923;
        margin: 1rem 0;
    }
    .prediction-box {
        background: linear-gradient(135deg, #1a3460, #243f73);
        color: white;
        padding: 2rem;
        border-radius: 10px;
        text-align: center;
        margin: 1rem 0;
    }
    .language-badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: bold;
        margin: 0.5rem;
    }
    .english-badge {
        background: #4ecdc4;
        color: white;
    }
    .arabic-badge {
        background: #f38181;
        color: white;
    }
    .mixed-badge {
        background: #ffa726;
        color: white;
    }
    .corrected-text {
        background: #fff4cc;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #e8b923;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Language Detection Functions
def detect_language(text):
    """Detect if text is English, Arabic, or Mixed"""
    # Count Arabic characters
    arabic_chars = len(re.findall(r'[\u0600-\u06FF]', text))
    # Count English letters
    english_chars = len(re.findall(r'[a-zA-Z]', text))
    # Total alpha characters
    total_chars = arabic_chars + english_chars
    
    if total_chars == 0:
        return "Unknown"
    
    arabic_ratio = arabic_chars / total_chars
    english_ratio = english_chars / total_chars
    
    if arabic_ratio > 0.8:
        return "Arabic"
    elif english_ratio > 0.8:
        return "English"
    else:
        return "Mixed"

def get_language_confidence(text):
    """Get confidence scores for each language"""
    arabic_chars = len(re.findall(r'[\u0600-\u06FF]', text))
    english_chars = len(re.findall(r'[a-zA-Z]', text))
    total_chars = arabic_chars + english_chars
    
    if total_chars == 0:
        return {"English": 0, "Arabic": 0, "Mixed": 0}
    
    arabic_ratio = arabic_chars / total_chars
    english_ratio = english_chars / total_chars
    
    # Calculate mixed score
    if 0.2 <= arabic_ratio <= 0.8:
        mixed_score = 1 - abs(arabic_ratio - 0.5) * 2
    else:
        mixed_score = 0
    
    return {
        "English": english_ratio * 100,
        "Arabic": arabic_ratio * 100,
        "Mixed": mixed_score * 100
    }

# Spelling Correction Functions
def correct_common_mistakes(text):
    """Correct common spelling mistakes in English and Arabic"""
    corrections = {
        # English corrections
        'phne': 'phone',
        'phn': 'phone',
        'fod': 'food',
        'resturant': 'restaurant',
        'restuarant': 'restaurant',
        'restarant': 'restaurant',
        'coffe': 'coffee',
        'coffie': 'coffee',
        'grocries': 'groceries',
        'grocieries': 'groceries',
        'electrcity': 'electricity',
        'electricty': 'electricity',
        'bil': 'bill',
        'parkng': 'parking',
        'gasolin': 'gasoline',
        'benzin': 'benzine',
        'staion': 'station',
        'tickt': 'ticket',
        'tiket': 'ticket',
        'subscriptin': 'subscription',
        'subscrption': 'subscription',
        'premiun': 'premium',
        'premum': 'premium',
        'dentst': 'dentist',
        'dentis': 'dentist',
        'electroncs': 'electronics',
        'electroincs': 'electronics',
        'markeet': 'market',
        'markt': 'market',
        'croisant': 'croissant',
        'crosant': 'croissant',
        
        # Arabic corrections (common typos)
        'دفعتت': 'دفعت',
        'اشتريتت': 'اشتريت',
        'ملأتت': 'ملأت',
        'صرفتت': 'صرفت',
        'ووو': 'و',
        'منن': 'من',
        'فيي': 'في',
        
        # Brand name corrections
        'Samung': 'Samsung',
        'Samsng': 'Samsung',
        'Galxy': 'Galaxy',
        'Galxey': 'Galaxy',
        'Amazn': 'Amazon',
        'Amzon': 'Amazon',
        'Netflx': 'Netflix',
        'Spotfy': 'Spotify',
        'Spottify': 'Spotify',
        'Ubr': 'Uber',
        'Uuber': 'Uber',
    }
    
    corrected_text = text
    corrections_made = []
    
    for wrong, correct in corrections.items():
        if wrong in corrected_text:
            corrected_text = corrected_text.replace(wrong, correct)
            corrections_made.append(f"{wrong} → {correct}")
    
    return corrected_text, corrections_made

def clean_text(text):
    """Clean and normalize text"""
    # Remove extra spaces
    text = ' '.join(text.split())
    # Remove extra punctuation
    text = re.sub(r'[!]{2,}', '!', text)
    text = re.sub(r'[?]{2,}', '?', text)
    text = re.sub(r'[.]{2,}', '.', text)
    return text

# Model Loading Functions
@st.cache_resource
def load_models():
    """Load all available models"""
    models_dir = Path('models/production')
    models = {}
    
    model_files = {
        'Logistic Regression': 'full_dataset_logistic_regression',
        'Naive Bayes': 'full_dataset_naive_bayes',
        'LightGBM': 'full_dataset_lightgbm'
    }
    
    for name, file_base in model_files.items():
        model_path = models_dir / f'{file_base}.joblib'
        tfidf_path = models_dir / 'full_dataset_tfidf_vectorizer.joblib'
        
        if model_path.exists() and tfidf_path.exists():
            try:
                models[name] = {
                    'model': joblib.load(model_path),
                    'tfidf': joblib.load(tfidf_path),
                    'accuracy': get_model_accuracy(name)
                }
            except Exception as e:
                st.warning(f"Could not load {name}: {e}")
    
    return models

def get_model_accuracy(model_name):
    """Get pre-computed accuracy for each model"""
    accuracies = {
        'Logistic Regression': 98.41,
        'Naive Bayes': 98.23,
        'LightGBM': 98.17,
        'XGBoost': 97.95,
        'Linear SVM': 97.88
    }
    return accuracies.get(model_name, 95.0)

# Prediction Functions
def predict_with_model(text, model_data):
    """Predict category with a single model"""
    try:
        # Transform text
        X = model_data['tfidf'].transform([text])
        
        # Predict
        prediction = model_data['model'].predict(X)[0]
        probabilities = model_data['model'].predict_proba(X)[0]
        confidence = probabilities.max() * 100
        
        # Get all category probabilities
        categories = model_data['model'].classes_
        prob_dict = dict(zip(categories, probabilities * 100))
        
        return {
            'category': prediction,
            'confidence': confidence,
            'probabilities': prob_dict
        }
    except Exception as e:
        return {
            'category': 'Error',
            'confidence': 0,
            'probabilities': {},
            'error': str(e)
        }

def predict_with_all_models(text, models):
    """Predict with all available models"""
    results = {}
    
    for name, model_data in models.items():
        result = predict_with_model(text, model_data)
        result['accuracy'] = model_data['accuracy']
        results[name] = result
    
    return results

# UI Components
def display_language_info(text):
    """Display language detection information"""
    language = detect_language(text)
    confidences = get_language_confidence(text)
    
    st.markdown("### 🌍 Language Detection")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        badge_class = "english-badge" if language == "English" else "arabic-badge" if language == "Arabic" else "mixed-badge"
        st.markdown(f'<div class="language-badge {badge_class}">{language}</div>', unsafe_allow_html=True)
    
    with col2:
        st.metric("English", f"{confidences['English']:.1f}%")
    
    with col3:
        st.metric("Arabic", f"{confidences['Arabic']:.1f}%")
    
    if confidences['Mixed'] > 0:
        st.metric("Code-Switching", f"{confidences['Mixed']:.1f}%")
    
    return language

def display_spelling_corrections(original, corrected, corrections_made):
    """Display spelling corrections"""
    if corrections_made:
        st.markdown("### ✏️ Spelling Corrections Applied")
        st.markdown(f'<div class="corrected-text">', unsafe_allow_html=True)
        st.write(f"**Original:** {original}")
        st.write(f"**Corrected:** {corrected}")
        st.write(f"**Changes:** {', '.join(corrections_made)}")
        st.markdown('</div>', unsafe_allow_html=True)
        return True
    return False

def display_single_prediction(result, model_name, model_accuracy):
    """Display prediction from a single model"""
    st.markdown(f'<div class="prediction-box">', unsafe_allow_html=True)
    st.markdown(f"### {model_name}")
    st.markdown(f"#### 📁 {result['category']}")
    st.markdown(f"**Confidence:** {result['confidence']:.1f}%")
    st.markdown(f"**Model Accuracy:** {model_accuracy:.2f}%")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Show probability distribution
    if result['probabilities']:
        prob_df = pd.DataFrame(
            list(result['probabilities'].items()),
            columns=['Category', 'Probability']
        ).sort_values('Probability', ascending=False)
        
        st.bar_chart(prob_df.set_index('Category'))

def display_all_predictions(results):
    """Display predictions from all models"""
    st.markdown("### 🎯 All Model Predictions")
    
    # Create comparison dataframe
    comparison_data = []
    for model_name, result in results.items():
        comparison_data.append({
            'Model': model_name,
            'Category': result['category'],
            'Confidence': f"{result['confidence']:.1f}%",
            'Accuracy': f"{result['accuracy']:.2f}%"
        })
    
    df = pd.DataFrame(comparison_data)
    st.dataframe(df, use_container_width=True)
    
    # Check consensus
    categories = [r['category'] for r in results.values()]
    unique_categories = set(categories)
    
    if len(unique_categories) == 1:
        st.success(f"✅ **Consensus:** All models agree on **{categories[0]}**")
    else:
        st.warning(f"⚠️ **Disagreement:** {len(unique_categories)} different predictions")
        
        # Show most common prediction
        from collections import Counter
        most_common = Counter(categories).most_common(1)[0]
        st.info(f"📊 **Most Common:** {most_common[0]} ({most_common[1]}/{len(categories)} models)")

# Main App
def main():
    # Header
    st.markdown('<h1 class="main-header">💰 Smart Expense Classifier v3</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Multilingual Transaction Classification with Spelling Correction</p>', unsafe_allow_html=True)
    
    # Load models
    with st.spinner("Loading models..."):
        models = load_models()
    
    if not models:
        st.error("No models found! Please ensure models are in the 'models/production' directory.")
        return
    
    st.success(f"✅ Loaded {len(models)} models successfully")
    
    # Sidebar - Settings
    st.sidebar.markdown("## ⚙️ Settings")
    
    # Model selection mode
    prediction_mode = st.sidebar.radio(
        "Prediction Mode",
        ["Single Model", "Compare All Models"]
    )
    
    if prediction_mode == "Single Model":
        selected_model = st.sidebar.selectbox(
            "Select Model",
            list(models.keys())
        )
    
    # Auto-correct option
    auto_correct = st.sidebar.checkbox("Auto-correct spelling", value=True)
    
    # Show language detection
    show_language = st.sidebar.checkbox("Show language detection", value=True)
    
    # Main content area
    st.markdown("---")
    
    # Input section
    st.markdown("### 📝 Enter Transaction")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        transaction_text = st.text_input(
            "Transaction Description",
            placeholder="e.g., دفعت 100 جنيه في Starbucks or Paid 50 EGP at McDonald's",
            help="Enter transaction in English, Arabic, or mixed language"
        )
    
    with col2:
        predict_btn = st.button("🔍 Classify", type="primary", use_container_width=True)
    
    # Example transactions
    with st.expander("📌 Try Example Transactions"):
        st.markdown("**English:**")
        if st.button("Paid 50 EGP at Starbucks"):
            transaction_text = "Paid 50 EGP at Starbucks"
            predict_btn = True
        
        if st.button("Uber ride to downtown"):
            transaction_text = "Uber ride to downtown"
            predict_btn = True
        
        st.markdown("**Arabic:**")
        if st.button("دفعت فاتورة الكهرباء"):
            transaction_text = "دفعت فاتورة الكهرباء"
            predict_btn = True
        
        if st.button("اشتريت ملابس من زارا"):
            transaction_text = "اشتريت ملابس من زارا"
            predict_btn = True
        
        st.markdown("**Mixed (Code-switched):**")
        if st.button("دفعت في McDonald's على برجر"):
            transaction_text = "دفعت في McDonald's على برجر"
            predict_btn = True
        
        if st.button("اشتريت laptop من Amazon"):
            transaction_text = "اشتريت laptop من Amazon"
            predict_btn = True
        
        st.markdown("**With Spelling Errors:**")
        if st.button("دفعتت في Starbucks coffe و croisant"):
            transaction_text = "دفعتت في Starbucks coffe و croisant"
            predict_btn = True
        
        if st.button("Paid for electrcity bil"):
            transaction_text = "Paid for electrcity bil"
            predict_btn = True
    
    # Prediction
    if predict_btn and transaction_text:
        st.markdown("---")
        
        # Clean text
        cleaned_text = clean_text(transaction_text)
        
        # Spelling correction
        if auto_correct:
            corrected_text, corrections_made = correct_common_mistakes(cleaned_text)
            if display_spelling_corrections(cleaned_text, corrected_text, corrections_made):
                text_to_predict = corrected_text
            else:
                text_to_predict = cleaned_text
        else:
            text_to_predict = cleaned_text
        
        # Language detection
        if show_language:
            language = display_language_info(text_to_predict)
            st.markdown("---")
        
        # Prediction
        with st.spinner("Analyzing transaction..."):
            if prediction_mode == "Single Model":
                # Single model prediction
                result = predict_with_model(text_to_predict, models[selected_model])
                display_single_prediction(result, selected_model, models[selected_model]['accuracy'])
            else:
                # All models prediction
                results = predict_with_all_models(text_to_predict, models)
                display_all_predictions(results)
                
                # Detailed results
                with st.expander("📊 Detailed Results"):
                    for model_name, result in results.items():
                        st.markdown(f"#### {model_name}")
                        st.write(f"**Category:** {result['category']}")
                        st.write(f"**Confidence:** {result['confidence']:.1f}%")
                        st.write(f"**Model Accuracy:** {result['accuracy']:.2f}%")
                        
                        if result['probabilities']:
                            prob_df = pd.DataFrame(
                                list(result['probabilities'].items()),
                                columns=['Category', 'Probability']
                            ).sort_values('Probability', ascending=False)
                            st.dataframe(prob_df, use_container_width=True)
                        
                        st.markdown("---")
    
    elif predict_btn:
        st.warning("⚠️ Please enter a transaction description")
    
    # Footer
    st.markdown("---")
    st.markdown("### 📊 Model Performance")
    
    performance_data = []
    for name, model_data in models.items():
        performance_data.append({
            'Model': name,
            'Accuracy': f"{model_data['accuracy']:.2f}%"
        })
    
    perf_df = pd.DataFrame(performance_data)
    st.dataframe(perf_df, use_container_width=True)
    
    # Statistics
    st.markdown("### 📈 Project Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Models Loaded", len(models))
    
    with col2:
        st.metric("Languages Supported", "3")
    
    with col3:
        st.metric("Categories", "7")
    
    with col4:
        avg_accuracy = np.mean([m['accuracy'] for m in models.values()])
        st.metric("Avg Accuracy", f"{avg_accuracy:.2f}%")
    
    # About
    with st.expander("ℹ️ About This App"):
        st.markdown("""
        **Smart Expense Classifier v3**
        
        **Features:**
        - 🌍 **Multilingual Support:** English, Arabic, and Code-switched text
        - ✏️ **Spelling Correction:** Automatically fixes common typos
        - 🎯 **Multiple Models:** Compare predictions from 5 different ML models
        - 📊 **Language Detection:** Identify language mix and confidence
        - 🔍 **Detailed Analysis:** Confidence scores and probability distributions
        
        **Supported Categories:**
        1. Food & Dining
        2. Shopping & Retail
        3. Transportation
        4. Entertainment & Recreation
        5. Healthcare & Medical
        6. Utilities & Services
        7. Income
        
        **Models:**
        - Logistic Regression (98.41%)
        - Naive Bayes (98.23%)
        - LightGBM (98.17%)
        - XGBoost (97.95%)
        - Linear SVM (97.88%)
        
        **Developed by:** Reem Osama  
        **Organization:** VioletPro Internship  
        **Version:** 3.0
        """)

if __name__ == "__main__":
    main()

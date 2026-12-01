"""
Smart Expense Classifier - Professional FinTech Interface
Modern dark theme financial dashboard with PRODUCTION MODELS (98.41% Accuracy)
Updated to use: Logistic Regression + TF-IDF Vectorizer + Label Encoder
"""

import streamlit as st
import joblib
import numpy as np
import pandas as pd
import re
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import random

# Page configuration
st.set_page_config(
    page_title="Smart Expense Classifier",
    page_icon="▶",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS - Professional FinTech Dark Theme
st.markdown("""
<style>
    /* Import Inter font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global Styles */
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main background */
    .main {
        background-color: #0B1120;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid #263449;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Text colors */
    .main, .main p, .main span, .main label {
        color: #F8FAFC !important;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #F8FAFC !important;
        font-weight: 600 !important;
    }
    
    /* Card styling */
    .card {
        background-color: #172235;
        border-radius: 14px;
        padding: 24px;
        border: 1px solid #263449;
        margin-bottom: 20px;
    }
    
    .card-title {
        color: #F8FAFC;
        font-size: 18px;
        font-weight: 600;
        margin-bottom: 8px;
    }
    
    .card-subtitle {
        color: #94A3B8;
        font-size: 14px;
        margin-bottom: 16px;
    }
    
    /* Logo section */
    .logo-section {
        padding: 20px;
        text-align: center;
        margin-bottom: 30px;
    }
    
    .app-title {
        color: #F8FAFC;
        font-size: 20px;
        font-weight: 700;
        margin: 10px 0 5px 0;
    }
    
    .app-subtitle {
        color: #94A3B8;
        font-size: 12px;
        margin: 0;
    }
    
    /* Sidebar sections */
    .sidebar-section {
        background-color: #172235;
        border-radius: 10px;
        padding: 16px;
        margin-bottom: 16px;
        border: 1px solid #263449;
    }
    
    .sidebar-section-title {
        color: #F8FAFC;
        font-size: 14px;
        font-weight: 600;
        margin-bottom: 12px;
    }
    
    .sidebar-info-item {
        color: #94A3B8;
        font-size: 13px;
        margin: 8px 0;
        line-height: 1.6;
    }
    
    .sidebar-info-label {
        color: #F8FAFC;
        font-weight: 500;
    }
    
    /* Category list */
    .category-item {
        color: #94A3B8;
        font-size: 13px;
        padding: 6px 0;
        border-bottom: 1px solid #263449;
    }
    
    .category-item:last-child {
        border-bottom: none;
    }
    
    .category-number {
        color: #3B82F6;
        font-weight: 600;
        margin-right: 8px;
    }
    
    /* Status badge */
    .status-badge {
        background-color: #10B981;
        color: #F8FAFC;
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 500;
        display: inline-block;
    }
    
    /* Input styling */
    .stTextInput input, .stTextArea textarea {
        background-color: #1E293B !important;
        border: 1px solid #263449 !important;
        border-radius: 10px !important;
        color: #F8FAFC !important;
        padding: 12px 16px !important;
        font-size: 14px !important;
    }
    
    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: #3B82F6 !important;
        box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.2) !important;
    }
    
    /* Button styling */
    .stButton button {
        background-color: #3B82F6 !important;
        color: #F8FAFC !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 16px 32px !important;
        font-weight: 600 !important;
        font-size: 16px !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3) !important;
    }
    
    .stButton button:hover {
        background-color: #2563EB !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 20px rgba(59, 130, 246, 0.5) !important;
    }
    
    /* Result card */
    .result-card {
        background: linear-gradient(135deg, #172235 0%, #1E293B 100%);
        border-radius: 14px;
        padding: 28px;
        border: 1px solid #263449;
        margin: 20px 0;
    }
    
    .result-category {
        color: #06B6D4;
        font-size: 28px;
        font-weight: 700;
        margin: 12px 0;
    }
    
    .result-confidence {
        color: #10B981;
        font-size: 24px;
        font-weight: 600;
    }
    
    .result-label {
        color: #94A3B8;
        font-size: 13px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 4px;
    }
    
    /* Progress bar */
    .custom-progress {
        background-color: #1E293B;
        border-radius: 8px;
        height: 8px;
        overflow: hidden;
        margin: 8px 0;
    }
    
    .custom-progress-fill {
        background: linear-gradient(90deg, #3B82F6, #06B6D4);
        height: 100%;
        transition: width 0.3s ease;
    }

</style>
""", unsafe_allow_html=True)

# Sample test data for each category
SAMPLE_DATA = {
    "Shopping & Retail": [
        "Amazon electronics purchase",
        "Zara clothing shopping",
        "IKEA furniture",
        "Nike shoes online",
        "Mobile phone purchase"
    ],
    "Food & Dining": [
        "Starbucks morning coffee",
        "McDonald's lunch meal",
        "Pizza Hut delivery",
        "Grocery shopping at Carrefour",
        "Restaurant dinner payment"
    ],
    "Transportation": [
        "Uber ride to airport",
        "Gas station fuel",
        "Metro card refill",
        "Parking fee downtown",
        "Taxi cab fare"
    ],
    "Entertainment & Recreation": [
        "Cinema tickets for movie",
        "Spotify Premium subscription",
        "Netflix monthly payment",
        "PlayStation Store game",
        "Concert tickets purchase"
    ],
    "Healthcare & Medical": [
        "Doctor consultation fee",
        "Pharmacy prescription",
        "Dental cleaning appointment",
        "Hospital emergency visit",
        "Medical test laboratory"
    ],
    "Utilities & Services": [
        "Electricity bill payment",
        "Internet service monthly",
        "Water bill quarterly",
        "Mobile phone bill",
        "Home maintenance service"
    ],
    "Income": [
        "Monthly salary payment",
        "Freelance project payment",
        "Investment dividend received",
        "Rental income deposit",
        "Bonus payment received"
    ]
}

# Load all production models (Top 3)
@st.cache_resource
def load_models():
    """Load the trained production models with error handling"""
    models = {}
    try:
        # Try loading from production folder first (with ../)
        models['Logistic Regression'] = joblib.load('../models/production/full_dataset_logistic_regression.joblib')
        models['Naive Bayes'] = joblib.load('../models/production/full_dataset_naive_bayes.joblib')
        models['LightGBM'] = joblib.load('../models/production/full_dataset_lightgbm.joblib')
        vectorizer = joblib.load('../models/production/full_dataset_tfidf_vectorizer.joblib')
        encoder = joblib.load('../models/production/full_dataset_label_encoder.joblib')
        return models, vectorizer, encoder, "production"
    except:
        try:
            # Try without ../
            models['Logistic Regression'] = joblib.load('models/production/full_dataset_logistic_regression.joblib')
            models['Naive Bayes'] = joblib.load('models/production/full_dataset_naive_bayes.joblib')
            models['LightGBM'] = joblib.load('models/production/full_dataset_lightgbm.joblib')
            vectorizer = joblib.load('models/production/full_dataset_tfidf_vectorizer.joblib')
            encoder = joblib.load('models/production/full_dataset_label_encoder.joblib')
            return models, vectorizer, encoder, "production"
        except Exception as e:
            st.error(f"Error loading models: {str(e)}")
            return None, None, None, None

def preprocess_text(text):
    """Preprocess transaction description"""
    text = str(text).lower()
    text = re.sub(r'[^a-z\s]', ' ', text)
    text = ' '.join(text.split())
    return text

def predict_transaction(text, model, vectorizer=None, encoder=None, model_type="production"):
    """Predict category for a transaction"""
    if not text or not text.strip():
        return None
    
    processed = preprocess_text(text)
    
    if model_type == "production" and vectorizer and encoder:
        # Use production pipeline
        X = vectorizer.transform([processed])
        prediction_encoded = model.predict(X)[0]
        prediction = encoder.inverse_transform([prediction_encoded])[0]
        probabilities = model.predict_proba(X)[0]
        confidence = max(probabilities)
        
        # Get all predictions sorted
        all_predictions = []
        for idx, prob in enumerate(probabilities):
            category = encoder.inverse_transform([idx])[0]
            all_predictions.append((category, prob))
        all_predictions.sort(key=lambda x: x[1], reverse=True)
    else:
        # Use legacy model
        prediction = model.predict([processed])[0]
        probabilities = model.predict_proba([processed])[0]
        confidence = max(probabilities)
        
        all_predictions = list(zip(model.classes_, probabilities))
        all_predictions.sort(key=lambda x: x[1], reverse=True)
    
    return {
        'category': prediction,
        'confidence': confidence,
        'all_predictions': all_predictions
    }

# Sidebar
with st.sidebar:
    # Logo and title
    st.markdown("""
    <div class="logo-section">
        <svg width="48" height="48" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M3 3v18h18" stroke="#3B82F6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M18 9l-5 5-4-4-6 6" stroke="#06B6D4" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <div class="app-title">Smart Expense Classifier</div>
        <div class="app-subtitle">AI-Powered Transaction Analysis</div>
    </div>
    """, unsafe_allow_html=True)
    
    # About section
    st.markdown("""
    <div class="sidebar-section">
        <div class="sidebar-section-title">▶ Top 3 Models</div>
        <div class="sidebar-info-item">
            <span class="sidebar-info-label">▸ Logistic Regression</span><br>98.41% Accuracy
        </div>
        <div class="sidebar-info-item">
            <span class="sidebar-info-label">▸ Naive Bayes</span><br>98.23% Accuracy
        </div>
        <div class="sidebar-info-item">
            <span class="sidebar-info-label">▸ LightGBM</span><br>98.17% Accuracy
        </div>
        <div class="sidebar-info-item" style="margin-top: 12px; line-height: 1.6;">
            Production-ready models with 98%+ accuracy and ultra-fast predictions.
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Categories section
    st.markdown("""
    <div class="sidebar-section">
        <div class="sidebar-section-title">▸ Supported Categories</div>
    """, unsafe_allow_html=True)
    
    categories = list(SAMPLE_DATA.keys())
    
    for i, cat in enumerate(categories, 1):
        st.markdown(f"""
        <div class="category-item">
            <span class="category-number">{i:02d}</span>{cat}
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Quick examples
    st.markdown("""
    <div class="sidebar-section">
        <div class="sidebar-section-title">▹ Quick Examples</div>
    """, unsafe_allow_html=True)
    
    examples = [
        "Starbucks coffee purchase",
        "Uber ride downtown",
        "Netflix subscription",
        "Doctor appointment",
        "Amazon electronics"
    ]
    
    for example in examples:
        if st.button(f"▪ {example}", key=f"example_{example}", use_container_width=True):
            st.session_state.selected_example = example
            st.rerun()
    
    st.markdown("</div>", unsafe_allow_html=True)

# Main content
models_dict, vectorizer, encoder, model_type = load_models()

if models_dict is None:
    st.error("▶ Model not found. Please ensure model files exist in models/production/ directory.")
    st.info("""
    **Required files:**
    - full_dataset_logistic_regression.joblib
    - full_dataset_naive_bayes.joblib
    - full_dataset_lightgbm.joblib
    - full_dataset_tfidf_vectorizer.joblib
    - full_dataset_label_encoder.joblib
    """)
    st.stop()

# Header
col1, col2 = st.columns([3, 1])
with col1:
    st.markdown("""
    <h1 style='margin-bottom: 8px;'>💳 Smart Expense Classifier</h1>
    <p style='color: #94A3B8; font-size: 16px; margin-top: 0;'>
        AI-Powered Transaction Categorization (98.41% Accuracy)
    </p>
    """, unsafe_allow_html=True)

with col2:
    model_badge_text = "Production Model" if model_type == "production" else "Legacy Model"
    st.markdown(f"""
    <div style='text-align: right; padding-top: 20px;'>
        <span class="status-badge">✓ {model_badge_text}</span>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Header
col1, col2 = st.columns([3, 1])
with col1:
    st.markdown("""
    <h1 style='margin-bottom: 8px;'>▶ Smart Expense Classifier</h1>
    <p style='color: #94A3B8; font-size: 16px; margin-top: 0;'>
        AI-Powered Transaction Categorization (Top 3 Models: 98%+ Accuracy)
    </p>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div style='text-align: right; padding-top: 20px;'>
        <span class="status-badge">▶ Production Models</span>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Create tabs for different views
tab1, tab2 = st.tabs(["▶ Model Comparison", "▸ All Models Performance"])

with tab1:
    # Main prediction interface with 3 models comparison
    st.markdown("""
    <div class="card">
        <div class="card-title">
            ▶ Transaction Classification - Top 3 Models
        </div>
        <div class="card-subtitle">
            Compare predictions from 3 best models side-by-side
        </div>
    """, unsafe_allow_html=True)
    
    # Initialize input value
    if 'selected_example' not in st.session_state:
        st.session_state.selected_example = ""
    
    # Use session state directly for text area
    user_input = st.text_area(
        "Transaction Description",
        value=st.session_state.selected_example,
        placeholder="e.g., Starbucks coffee, Uber ride, Netflix subscription, Doctor appointment...",
        height=100,
        label_visibility="collapsed"
    )
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Action buttons - Equal sized (1:1:1 ratio)
    col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 1])
    
    with col_btn1:
        predict_clicked = st.button(
            "▶ Predict Category",
            type="primary",
            use_container_width=True,
            key="predict_btn"
        )
    
    with col_btn2:
        if st.button("▹ Clear", use_container_width=True, key="clear_btn"):
            st.session_state.selected_example = ""
            if 'last_results' in st.session_state:
                del st.session_state['last_results']
            st.rerun()
    
    with col_btn3:
        if st.button("▸ Random", use_container_width=True, key="random_btn"):
            # Generate random example from all categories
            all_examples = [ex for cat_examples in SAMPLE_DATA.values() for ex in cat_examples]
            st.session_state.selected_example = random.choice(all_examples)
            st.rerun()
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Handle prediction for all 3 models
    if predict_clicked and user_input and user_input.strip():
        with st.spinner("▶ Analyzing transaction with 3 models..."):
            results = {}
            for model_name, model in models_dict.items():
                result = predict_transaction(user_input, model, vectorizer, encoder, model_type)
                if result:
                    results[model_name] = result
            
            if results:
                st.session_state['last_results'] = results
                st.session_state['last_input'] = user_input
    
    # Display results for all 3 models side-by-side
    if 'last_results' in st.session_state:
        results = st.session_state['last_results']
        user_input_stored = st.session_state.get('last_input', '')
        
        st.markdown("""
        <div style="margin-top: 30px;">
            <h3 style="color: #F8FAFC; margin-bottom: 20px;">▶ Comparison Results</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # Create 3 columns for model comparison
        model_cols = st.columns(3)
        
        model_names = ['Logistic Regression', 'Naive Bayes', 'LightGBM']
        model_icons = ['▸', '▹', '▪']
        
        for idx, (model_name, icon) in enumerate(zip(model_names, model_icons)):
            with model_cols[idx]:
                result = results.get(model_name, {})
                if result:
                    st.markdown(f"""
                    <div class="result-card">
                        <div class="result-label">{icon} {model_name}</div>
                        <div class="result-category">{result['category']}</div>
                        
                        <div class="result-label" style="margin-top: 20px;">▶ Confidence</div>
                        <div class="result-confidence">{result['confidence']*100:.2f}%</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Top 3 predictions for this model
                    st.markdown("""
                    <div style="background-color: #172235; border-radius: 10px; padding: 16px; margin-top: 12px;">
                        <div style="color: #94A3B8; font-size: 12px; margin-bottom: 12px;">Top 3 Predictions</div>
                    """, unsafe_allow_html=True)
                    
                    for i, (cat, prob) in enumerate(result['all_predictions'][:3], 1):
                        st.markdown(f"""
                        <div style="margin: 8px 0;">
                            <div style="display: flex; justify-content: space-between;">
                                <span style="color: #F8FAFC; font-size: 12px;">{i}. {cat}</span>
                                <span style="color: #06B6D4; font-size: 12px; font-weight: 600;">{prob*100:.1f}%</span>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    st.markdown("</div>", unsafe_allow_html=True)
        
        # Confidence comparison chart
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""
        <div class="card">
            <div class="card-title">▶ Confidence Comparison</div>
        """, unsafe_allow_html=True)
        
        # Create comparison bar chart
        model_names_list = list(results.keys())
        confidences = [results[m]['confidence'] * 100 for m in model_names_list]
        
        fig_comparison = go.Figure(data=[
            go.Bar(
                x=model_names_list,
                y=confidences,
                marker=dict(
                    color=['#3B82F6', '#06B6D4', '#10B981'],
                    line=dict(color='#263449', width=1)
                ),
                text=[f'{c:.2f}%' for c in confidences],
                textposition='outside',
                textfont=dict(color='#F8FAFC', size=14, family='Inter')
            )
        ])
        
        fig_comparison.update_layout(
            paper_bgcolor='#172235',
            plot_bgcolor='#172235',
            font={'color': '#F8FAFC', 'family': 'Inter'},
            height=300,
            margin=dict(l=20, r=20, t=20, b=60),
            yaxis=dict(
                showgrid=True,
                gridcolor='#263449',
                range=[0, 105],
                title="Confidence (%)"
            ),
            xaxis=dict(
                showgrid=False,
                tickangle=-15
            )
        )
        
        st.plotly_chart(fig_comparison, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

with tab2:
    # All models performance page
    st.markdown("""
    <div class="card">
        <div class="card-title">▸ All Models Performance Analysis</div>
        <div class="card-subtitle">Complete comparison of 12 trained models</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Load CSV data
    try:
        csv_path_options = [
            '../reports/full_dataset_model_comparison.csv',
            'reports/full_dataset_model_comparison.csv',
            'C:/Users/Cairo Lap/violetpro_Internship/Smart-Expense-Classifier/reports/full_dataset_model_comparison.csv'
        ]
        
        df_models = None
        for csv_path in csv_path_options:
            try:
                df_models = pd.read_csv(csv_path)
                break
            except:
                continue
        
        if df_models is not None:
            # Accuracy comparison chart
            st.markdown("""
            <div class="card">
                <div class="card-title">▶ Accuracy Comparison</div>
            """, unsafe_allow_html=True)
            
            # Create color gradient based on accuracy (green for high, yellow for medium, red for low)
            colors = []
            for acc in df_models['Accuracy']:
                if acc >= 95:
                    colors.append('#10B981')  # Green for 95%+
                elif acc >= 85:
                    colors.append('#3B82F6')  # Blue for 85-95%
                elif acc >= 70:
                    colors.append('#F59E0B')  # Orange for 70-85%
                else:
                    colors.append('#EF4444')  # Red for <70%
            
            fig_accuracy = go.Figure(data=[
                go.Bar(
                    x=df_models['Model'],
                    y=df_models['Accuracy'],
                    marker=dict(
                        color=colors,
                        line=dict(color='#263449', width=2),
                        pattern_shape="",
                    ),
                    text=[f'<b>{a:.2f}%</b>' for a in df_models['Accuracy']],
                    textposition='outside',
                    textfont=dict(color='#F8FAFC', size=12, family='Inter'),
                    hovertemplate='<b>%{x}</b><br>Accuracy: %{y:.2f}%<extra></extra>',
                )
            ])
            
            fig_accuracy.update_layout(
                paper_bgcolor='#172235',
                plot_bgcolor='#172235',
                font={'color': '#F8FAFC', 'family': 'Inter'},
                height=450,
                margin=dict(l=40, r=40, t=40, b=130),
                yaxis=dict(
                    showgrid=True,
                    gridcolor='#263449',
                    gridwidth=1,
                    title=dict(
                        text="<b>Accuracy (%)</b>",
                        font=dict(size=14, color='#F8FAFC')
                    ),
                    range=[0, 105],
                    tickfont=dict(size=11, color='#94A3B8'),
                    zeroline=True,
                    zerolinecolor='#263449',
                    zerolinewidth=2
                ),
                xaxis=dict(
                    showgrid=False,
                    tickangle=-45,
                    tickfont=dict(size=11, color='#F8FAFC'),
                    title=dict(
                        text="<b>Model</b>",
                        font=dict(size=14, color='#F8FAFC')
                    )
                ),
                hoverlabel=dict(
                    bgcolor='#1E293B',
                    font_size=12,
                    font_family='Inter',
                    bordercolor='#3B82F6'
                )
            )
            
            st.plotly_chart(fig_accuracy, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Training time comparison
            st.markdown("""
            <div class="card">
                <div class="card-title">▶ Training Time Comparison</div>
            """, unsafe_allow_html=True)
            
            # Extract numeric training time for plotting
            def parse_train_time(time_str):
                """Convert train time string to seconds"""
                if 'h' in str(time_str):
                    return float(str(time_str).replace('h', '')) * 3600
                elif 'm' in str(time_str):
                    return float(str(time_str).replace('m', '')) * 60
                elif 's' in str(time_str):
                    return float(str(time_str).replace('s', ''))
                return 0
            
            df_models['Train_Time_Seconds'] = df_models['Train Time'].apply(parse_train_time)
            
            # Create color gradient based on training time (green for fast, red for slow)
            time_colors = []
            for t in df_models['Train_Time_Seconds']:
                if t < 60:  # < 1 minute
                    time_colors.append('#10B981')  # Green
                elif t < 300:  # < 5 minutes
                    time_colors.append('#3B82F6')  # Blue
                elif t < 3600:  # < 1 hour
                    time_colors.append('#F59E0B')  # Orange
                else:  # > 1 hour
                    time_colors.append('#EF4444')  # Red
            
            fig_time = go.Figure(data=[
                go.Bar(
                    x=df_models['Model'],
                    y=df_models['Train_Time_Seconds'],
                    marker=dict(
                        color=time_colors,
                        line=dict(color='#263449', width=2)
                    ),
                    text=[f'<b>{t}</b>' for t in df_models['Train Time']],
                    textposition='outside',
                    textfont=dict(color='#F8FAFC', size=12, family='Inter'),
                    hovertemplate='<b>%{x}</b><br>Training Time: %{text}<extra></extra>',
                )
            ])
            
            fig_time.update_layout(
                paper_bgcolor='#172235',
                plot_bgcolor='#172235',
                font={'color': '#F8FAFC', 'family': 'Inter'},
                height=450,
                margin=dict(l=40, r=40, t=40, b=130),
                yaxis=dict(
                    showgrid=True,
                    gridcolor='#263449',
                    gridwidth=1,
                    title=dict(
                        text="<b>Training Time (seconds)</b>",
                        font=dict(size=14, color='#F8FAFC')
                    ),
                    tickfont=dict(size=11, color='#94A3B8'),
                    zeroline=True,
                    zerolinecolor='#263449',
                    zerolinewidth=2
                ),
                xaxis=dict(
                    showgrid=False,
                    tickangle=-45,
                    tickfont=dict(size=11, color='#F8FAFC'),
                    title=dict(
                        text="<b>Model</b>",
                        font=dict(size=14, color='#F8FAFC')
                    )
                ),
                hoverlabel=dict(
                    bgcolor='#1E293B',
                    font_size=12,
                    font_family='Inter',
                    bordercolor='#3B82F6'
                )
            )
            
            st.plotly_chart(fig_time, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Detailed metrics table
            st.markdown("""
            <div class="card">
                <div class="card-title">▶ Detailed Performance Metrics</div>
            """, unsafe_allow_html=True)
            
            # Style the dataframe
            styled_df = df_models[['Model', 'Accuracy', 'Precision', 'Recall', 'F1-Score', 'Train Time', 'Response Time (ms)']].copy()
            
            st.dataframe(
                styled_df,
                use_container_width=True,
                hide_index=True,
                height=400
            )
            
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Summary statistics
            col_stat1, col_stat2, col_stat3, col_stat4 = st.columns(4)
            
            with col_stat1:
                st.markdown(f"""
                <div class="card" style="text-align: center;">
                    <div class="card-subtitle">Best Accuracy</div>
                    <div class="result-confidence">{df_models['Accuracy'].max():.2f}%</div>
                    <div style="color: #94A3B8; font-size: 12px; margin-top: 8px;">{df_models.loc[df_models['Accuracy'].idxmax(), 'Model']}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col_stat2:
                st.markdown(f"""
                <div class="card" style="text-align: center;">
                    <div class="card-subtitle">Avg Accuracy</div>
                    <div class="result-confidence">{df_models['Accuracy'].mean():.2f}%</div>
                    <div style="color: #94A3B8; font-size: 12px; margin-top: 8px;">All Models</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col_stat3:
                fastest_model = df_models.loc[df_models['Train_Time_Seconds'].idxmin(), 'Model']
                fastest_time = df_models['Train Time'].iloc[df_models['Train_Time_Seconds'].idxmin()]
                st.markdown(f"""
                <div class="card" style="text-align: center;">
                    <div class="card-subtitle">Fastest Training</div>
                    <div class="result-confidence">{fastest_time}</div>
                    <div style="color: #94A3B8; font-size: 12px; margin-top: 8px;">{fastest_model}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col_stat4:
                st.markdown(f"""
                <div class="card" style="text-align: center;">
                    <div class="card-subtitle">Models Tested</div>
                    <div class="result-confidence">{len(df_models)}</div>
                    <div style="color: #94A3B8; font-size: 12px; margin-top: 8px;">Total Models</div>
                </div>
                """, unsafe_allow_html=True)
            
            # Download button for CSV
            st.markdown("<br>", unsafe_allow_html=True)
            csv_data = df_models.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="▶ Download Full Report (CSV)",
                data=csv_data,
                file_name="model_comparison_report.csv",
                mime="text/csv",
                use_container_width=True
            )
            
        else:
            st.error("▶ Could not load model comparison CSV file")
            st.info("Expected path: reports/full_dataset_model_comparison.csv")
    
    except Exception as e:
        st.error(f"▶ Error loading performance data: {str(e)}")

# Footer
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
<div style="text-align: center; color: #94A3B8; font-size: 12px; padding: 20px;">
    <p>Smart Expense Classifier v3.0 | Top 3 Production Models (98%+ Accuracy)</p>
    <p>Logistic Regression (98.41%) | Naive Bayes (98.23%) | LightGBM (98.17%)</p>
</div>
""", unsafe_allow_html=True)

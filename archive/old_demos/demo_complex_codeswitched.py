"""
Gradio Demo for Complex Code-Switched Models
Features:
- Test all 5 trained models
- Generate synthetic test data
- Compare response times
- Interactive prediction interface
"""

import gradio as gr
import joblib
import pandas as pd
import numpy as np
import time
import random
from pathlib import Path

# Load all models
MODELS_DIR = Path('models/complex_codeswitched_models')

print("Loading models...")
models = {}
model_files = {
    'Naive Bayes': 'naive_bayes.pkl',
    'LightGBM': 'lightgbm.pkl',
    'Random Forest': 'random_forest.pkl',
    'Linear SVM': 'linear_svm.pkl',
    'Logistic Regression': 'logistic_regression.pkl'
}

for name, filename in model_files.items():
    try:
        models[name] = joblib.load(MODELS_DIR / filename)
        print(f"  Loaded: {name}")
    except Exception as e:
        print(f"  Failed to load {name}: {e}")

# Load vectorizer and encoder
tfidf = joblib.load(MODELS_DIR / 'tfidf_vectorizer.pkl')
le = joblib.load(MODELS_DIR / 'label_encoder.pkl')
print(f"Loaded vectorizer and encoder")
print(f"Categories: {', '.join(le.classes_)}\n")

# Sample data templates for generation
TEMPLATES = {
    'Food & Dining': [
        "اشتريت {item} من {place}",
        "دفعت {amount} في {place} على {item}",
        "bought {item} from {place}",
        "paid for {item} at {place}",
        "اكلت {item} في restaurant {place}",
        "ordered {item} من {place} delivery",
        "breakfast في {place} with {item}",
        "دفعت bill في {place} للطعام",
    ],
    'Shopping & Retail': [
        "اشتريت {item} من {place}",
        "bought {item} from store {place}",
        "shopping في {place} اشتريت {item}",
        "دفعت {amount} في {place} for {item}",
        "purchased {item} من السوق",
        "online shopping {item} على {place}",
        "اشتريت clothes من {place}",
    ],
    'Transportation': [
        "دفعت {amount} for {item} to {place}",
        "took {item} من {place}",
        "paid for {item} ride",
        "استخدمت {item} للذهاب الى {place}",
        "booking {item} على app",
        "transportation في {item}",
        "دفعت taxi fare to {place}",
    ],
    'Utilities & Services': [
        "دفعت فاتورة {item}",
        "paid {item} bill",
        "دفعت {amount} for {item} service",
        "subscription في {item}",
        "دفعت ل {item} monthly",
        "bill payment for {item}",
        "paid for internet and {item}",
    ],
    'Entertainment & Recreation': [
        "watched {item} في {place}",
        "دفعت ticket ل {item}",
        "went to {place} for {item}",
        "entertainment في {place}",
        "booking tickets ل {item}",
        "دفعت {amount} في {place} للترفيه",
    ],
    'Healthcare & Medical': [
        "دفعت ل {item} في {place}",
        "medical checkup في hospital",
        "bought medicine for {item}",
        "دفعت doctor fee",
        "pharmacy اشتريت {item}",
        "health insurance payment",
    ],
    'Income': [
        "salary payment received",
        "استلمت راتب من company",
        "freelance payment for {item}",
        "دخل من {item}",
        "bonus received",
        "income من {item}",
    ]
}

ITEMS = {
    'Food & Dining': ['coffee', 'قهوة', 'burger', 'pizza', 'shawarma', 'breakfast', 'lunch', 'dinner', 'sandwich'],
    'Shopping & Retail': ['clothes', 'ملابس', 'shoes', 'phone', 'laptop', 'bag', 'watch', 'groceries', 'electronics'],
    'Transportation': ['uber', 'taxi', 'bus', 'metro', 'careem', 'ride', 'trip'],
    'Utilities & Services': ['electricity', 'كهرباء', 'water', 'internet', 'phone bill', 'gas', 'wifi'],
    'Entertainment & Recreation': ['movie', 'cinema', 'concert', 'game', 'gym', 'sports', 'music'],
    'Healthcare & Medical': ['medicine', 'دواء', 'vitamins', 'checkup', 'consultation', 'pills'],
    'Income': ['project', 'work', 'عمل', 'contract', 'service']
}

PLACES = ['Starbucks', 'McDonalds', 'KFC', 'Carrefour', 'Amazon', 'Zara', 'H&M', 'Uber', 'mall', 'السوق']
AMOUNTS = ['50 EGP', '100 pounds', '200 جنيه', '30 EGP', '500 LE']

def generate_test_transaction(category=None):
    """Generate a synthetic test transaction"""
    if category is None or category == "Random":
        category = random.choice(list(TEMPLATES.keys()))
    
    template = random.choice(TEMPLATES[category])
    item = random.choice(ITEMS.get(category, ['item']))
    place = random.choice(PLACES)
    amount = random.choice(AMOUNTS)
    
    # Replace placeholders
    transaction = template.format(
        item=item,
        place=place,
        amount=amount
    )
    
    # Add some spelling mistakes randomly
    if random.random() > 0.7:
        mistakes = {
            'bought': 'boughtt',
            'coffee': 'coffe',
            'paid': 'payed',
            'electricity': 'electrcity',
            'bill': 'bil'
        }
        for correct, wrong in mistakes.items():
            if correct in transaction and random.random() > 0.5:
                transaction = transaction.replace(correct, wrong)
    
    return transaction, category

def predict_single_model(text, model_name):
    """Predict with a single model and measure time"""
    start_time = time.time()
    
    # Transform text
    X = tfidf.transform([text])
    
    # Predict
    model = models[model_name]
    prediction = model.predict(X)[0]
    
    # Get confidence - LinearSVC doesn't have predict_proba
    if hasattr(model, 'predict_proba'):
        probabilities = model.predict_proba(X)[0]
        confidence = probabilities.max() * 100
    else:
        # For LinearSVC, use decision_function
        decision_values = model.decision_function(X)[0]
        # Normalize to 0-100 range
        confidence = min(100.0, max(50.0, 50 + abs(decision_values.max()) * 10))
    
    # Get category
    category = le.inverse_transform([prediction])[0]
    
    response_time = (time.time() - start_time) * 1000  # milliseconds
    
    return category, confidence, response_time

def predict_all_models(text):
    """Predict with all models and return comparison"""
    results = []
    
    for model_name in models.keys():
        category, confidence, response_time = predict_single_model(text, model_name)
        results.append({
            'Model': model_name,
            'Predicted Category': category,
            'Confidence': f"{confidence:.2f}%",
            'Response Time': f"{response_time:.2f} ms"
        })
    
    df = pd.DataFrame(results)
    
    # Find fastest and most confident
    response_times = [float(r['Response Time'].replace(' ms', '')) for r in results]
    confidences = [float(r['Confidence'].replace('%', '')) for r in results]
    
    fastest_idx = response_times.index(min(response_times))
    most_confident_idx = confidences.index(max(confidences))
    
    summary = f"""
### Analysis Summary:
- **Fastest Model:** {results[fastest_idx]['Model']} ({results[fastest_idx]['Response Time']})
- **Most Confident:** {results[most_confident_idx]['Model']} ({results[most_confident_idx]['Confidence']})
- **Average Response Time:** {sum(response_times)/len(response_times):.2f} ms
- **Agreement:** {len(set(r['Predicted Category'] for r in results))} different predictions
"""
    
    return df, summary

def generate_and_predict():
    """Generate a random transaction and predict with all models"""
    transaction, actual_category = generate_test_transaction()
    df, summary = predict_all_models(transaction)
    
    info = f"**Generated Transaction:** {transaction}\n**Actual Category:** {actual_category}\n"
    
    return transaction, info + summary, df

def generate_category_data(category):
    """Generate transaction for specific category"""
    transaction, actual_category = generate_test_transaction(category)
    return transaction

def predict_transaction(text, model_choice):
    """Predict a single transaction"""
    if not text.strip():
        return "Please enter a transaction text", ""
    
    if model_choice == "All Models":
        df, summary = predict_all_models(text)
        return summary, df
    else:
        category, confidence, response_time = predict_single_model(text, model_choice)
        result = f"""
### Prediction Result:
- **Model:** {model_choice}
- **Predicted Category:** {category}
- **Confidence:** {confidence:.2f}%
- **Response Time:** {response_time:.2f} ms
"""
        return result, pd.DataFrame()

# Create Gradio Interface
with gr.Blocks(title="Complex Code-Switched Expense Classifier", theme=gr.themes.Soft()) as demo:
    gr.Markdown("""
    # Complex Code-Switched Expense Classifier Demo
    
    Test trained ML models on complex Arabic-English code-switched transactions.
    
    **Features:**
    - Test all 5 trained models (Naive Bayes, LightGBM, Random Forest, Linear SVM, Logistic Regression)
    - Generate synthetic test data
    - Compare response times and accuracy
    - Interactive prediction interface
    """)
    
    with gr.Tab("Single Prediction"):
        gr.Markdown("### Predict a Transaction")
        
        with gr.Row():
            with gr.Column():
                input_text = gr.Textbox(
                    label="Enter Transaction Description",
                    placeholder="e.g., اشتريت coffee من Starbucks",
                    lines=3
                )
                
                model_select = gr.Dropdown(
                    choices=["All Models"] + list(models.keys()),
                    value="All Models",
                    label="Select Model"
                )
                
                predict_btn = gr.Button("🔍 Predict", variant="primary", size="lg")
            
            with gr.Column():
                prediction_output = gr.Markdown(label="Prediction Result")
                comparison_table = gr.DataFrame(label="Model Comparison")
        
        predict_btn.click(
            fn=predict_transaction,
            inputs=[input_text, model_select],
            outputs=[prediction_output, comparison_table]
        )
        
        gr.Markdown("### Quick Test Examples")
        examples = [
            "اشتريت coffee من Starbucks",
            "دفعت rent للشقة",
            "bought laptop from Amazon",
            "paid for electrcity bil",
            "اكلت burger في McDonalds",
            "uber ride to downtown",
            "دفعت فاتورة الانترنت"
        ]
        
        gr.Examples(
            examples=examples,
            inputs=input_text
        )
    
    with gr.Tab("Generate & Test"):
        gr.Markdown("### Generate Synthetic Test Data")
        gr.Markdown("Generate random transactions and test all models automatically")
        
        with gr.Row():
            category_select = gr.Dropdown(
                choices=["Random"] + list(TEMPLATES.keys()),
                value="Random",
                label="Select Category (or Random)"
            )
            generate_btn = gr.Button("🎲 Generate & Predict", variant="primary", size="lg")
        
        generated_text = gr.Textbox(label="Generated Transaction", lines=2)
        
        with gr.Row():
            with gr.Column():
                analysis_output = gr.Markdown(label="Analysis")
            with gr.Column():
                results_table = gr.DataFrame(label="All Models Results")
        
        generate_btn.click(
            fn=generate_and_predict,
            outputs=[generated_text, analysis_output, results_table]
        )
        
        gr.Markdown("### Generate by Category")
        gr.Markdown("Generate a transaction for a specific category to test")
        
        with gr.Row():
            for category in list(TEMPLATES.keys())[:4]:
                gr.Button(category, size="sm").click(
                    fn=lambda c=category: generate_category_data(c),
                    outputs=generated_text
                )
        
        with gr.Row():
            for category in list(TEMPLATES.keys())[4:]:
                gr.Button(category, size="sm").click(
                    fn=lambda c=category: generate_category_data(c),
                    outputs=generated_text
                )
    
    with gr.Tab("Batch Testing"):
        gr.Markdown("### Batch Test Multiple Transactions")
        
        num_tests = gr.Slider(
            minimum=5,
            maximum=50,
            value=10,
            step=5,
            label="Number of Tests"
        )
        
        batch_btn = gr.Button("🚀 Run Batch Test", variant="primary", size="lg")
        
        batch_output = gr.Markdown(label="Batch Test Results")
        batch_table = gr.DataFrame(label="Detailed Results")
        
        def run_batch_test(n):
            results = []
            total_times = {model: [] for model in models.keys()}
            
            for i in range(n):
                transaction, actual = generate_test_transaction()
                
                for model_name in models.keys():
                    category, confidence, response_time = predict_single_model(transaction, model_name)
                    total_times[model_name].append(response_time)
                    
                    results.append({
                        'Test #': i+1,
                        'Transaction': transaction[:50] + '...' if len(transaction) > 50 else transaction,
                        'Actual': actual,
                        'Model': model_name,
                        'Predicted': category,
                        'Correct': 'Yes' if category == actual else 'No',
                        'Confidence': f"{confidence:.1f}%",
                        'Time (ms)': f"{response_time:.2f}"
                    })
            
            df = pd.DataFrame(results)
            
            # Calculate statistics
            stats = []
            for model_name in models.keys():
                model_results = df[df['Model'] == model_name]
                accuracy = (model_results['Correct'] == 'Yes').sum() / len(model_results) * 100
                avg_time = sum(total_times[model_name]) / len(total_times[model_name])
                
                stats.append({
                    'Model': model_name,
                    'Accuracy': f"{accuracy:.1f}%",
                    'Avg Response Time': f"{avg_time:.2f} ms",
                    'Total Tests': len(model_results)
                })
            
            stats_df = pd.DataFrame(stats)
            
            summary = f"""
### Batch Test Summary ({n} transactions per model):

**Best Accuracy:** {stats_df.loc[stats_df['Accuracy'].str.replace('%','').astype(float).idxmax(), 'Model']}
**Fastest Model:** {stats_df.loc[stats_df['Avg Response Time'].str.replace(' ms','').astype(float).idxmin(), 'Model']}

"""
            
            return summary + "\n" + stats_df.to_markdown(index=False), df
        
        batch_btn.click(
            fn=run_batch_test,
            inputs=num_tests,
            outputs=[batch_output, batch_table]
        )
    
    with gr.Tab("Model Info"):
        gr.Markdown(f"""
        ## Model Information
        
        ### Trained Models: {len(models)}
        
        | Model | Test Accuracy | Training Time |
        |-------|--------------|---------------|
        | Naive Bayes | 83.21% | 0.12s |
        | LightGBM | 82.61% | 36.26s |
        | Random Forest | 82.52% | 31.60s |
        | Linear SVM | 82.37% | 91.52s |
        | Logistic Regression | 82.32% | 6.11s |
        
        ### Dataset
        - **Source:** complex_codeswitched_100k.csv
        - **Size:** 100,000 transactions
        - **Languages:** Complex Arabic-English code-switching
        - **Split:** 70% Train / 15% Validation / 15% Test
        
        ### Categories: {len(le.classes_)}
        {', '.join(le.classes_)}
        
        ### Training Configuration
        - **TF-IDF:** max_features=5000, ngram_range=(1,2)
        - **Balancing:** SMOTE applied to training set
        - **Models Location:** models/complex_codeswitched_models/
        
        ### Response Time Expectations
        - **Naive Bayes:** ~1-2 ms (Fastest)
        - **Logistic Regression:** ~2-3 ms
        - **Linear SVM:** ~2-3 ms
        - **Random Forest:** ~5-10 ms
        - **LightGBM:** ~5-10 ms
        """)

# Launch the demo
if __name__ == "__main__":
    demo.launch(
        share=False,
        server_name="localhost",
        server_port=7860,
        show_error=True
    )

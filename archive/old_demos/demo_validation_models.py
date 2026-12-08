"""
Gradio Demo for Validation Models (from notebook 08_Validation_Gradio_Pipeline.ipynb)
Dataset: mixed_arabic_english_1M.csv
Features:
- Test validation-trained models
- Generate test data
- Compare response times
- Batch testing
"""

import gradio as gr
import joblib
import pandas as pd
import numpy as np
import time
import random
from pathlib import Path

# Load all models
MODELS_DIR = Path('models/validation_models')

print("Loading validation models...")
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

# Sample data templates for generation (mixed Arabic-English)
TEMPLATES = {
    'Food & Dining': [
        "bought {item} from {place}",
        "paid for {item} at {place}",
        "dinner at {place}",
        "breakfast {item}",
        "lunch في {place}",
        "ordered {item} delivery",
        "coffee at {place}",
        "fast food {item}",
    ],
    'Shopping & Retail': [
        "bought {item} from {place}",
        "shopping at {place}",
        "purchased {item}",
        "online order {item}",
        "bought clothes {place}",
        "new {item} from store",
        "shopping mall {place}",
    ],
    'Transportation': [
        "uber to {place}",
        "taxi ride {place}",
        "bus ticket",
        "metro card",
        "careem to {place}",
        "gas station",
        "parking fee {place}",
        "car maintenance",
    ],
    'Utilities & Services': [
        "electricity bill",
        "water bill",
        "internet payment",
        "phone bill",
        "gas bill",
        "subscription {item}",
        "service payment",
    ],
    'Entertainment & Recreation': [
        "movie ticket {place}",
        "cinema {place}",
        "gym membership",
        "concert ticket",
        "gaming {item}",
        "sports {place}",
        "entertainment {item}",
    ],
    'Healthcare & Medical': [
        "pharmacy {item}",
        "doctor visit",
        "medicine {item}",
        "medical checkup",
        "hospital {place}",
        "healthcare {item}",
    ],
    'Income': [
        "salary payment",
        "freelance project",
        "bonus received",
        "income from {item}",
        "payment received",
    ]
}

ITEMS = ['coffee', 'burger', 'pizza', 'laptop', 'phone', 'clothes', 'medicine', 'ticket', 'subscription', 'service']
PLACES = ['Starbucks', 'McDonalds', 'mall', 'Amazon', 'downtown', 'hospital', 'cinema', 'store']

# Common spelling mistakes to add
SPELLING_MISTAKES = {
    'bought': ['boughtt', 'bought', 'bougt'],
    'paid': ['payed', 'paid', 'payd'],
    'coffee': ['coffe', 'cofee', 'coffee'],
    'electricity': ['electrcity', 'electricty', 'electricity'],
    'bill': ['bil', 'bill', 'bil'],
    'shopping': ['shoping', 'shopping'],
    'service': ['servise', 'servic', 'service'],
    'received': ['recieved', 'recived', 'received']
}

def add_spelling_mistakes(text):
    """Add realistic spelling mistakes to text"""
    for correct, mistakes in SPELLING_MISTAKES.items():
        if correct in text.lower():
            # 40% chance to add mistake
            if random.random() > 0.6:
                mistake = random.choice(mistakes)
                if correct in text:
                    text = text.replace(correct, mistake)
                elif correct.capitalize() in text:
                    text = text.replace(correct.capitalize(), mistake.capitalize())
    return text

def generate_test_transaction(category=None):
    """Generate a synthetic test transaction with spelling mistakes"""
    if category is None or category == "Random":
        category = random.choice(list(TEMPLATES.keys()))
    
    template = random.choice(TEMPLATES[category])
    item = random.choice(ITEMS)
    place = random.choice(PLACES)
    
    transaction = template.format(item=item, place=place)
    
    # Add spelling mistakes
    transaction = add_spelling_mistakes(transaction)
    
    return transaction, category

def predict_single_model(text, model_name):
    """Predict with a single model and measure time"""
    start_time = time.time()
    
    # Transform text
    X = tfidf.transform([text])
    
    # Predict
    model = models[model_name]
    prediction = model.predict(X)[0]
    
    # Get confidence - handle models without predict_proba
    if hasattr(model, 'predict_proba'):
        probabilities = model.predict_proba(X)[0]
        confidence = probabilities.max() * 100
    else:
        # For LinearSVC
        decision_values = model.decision_function(X)[0]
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
- **Consensus:** {len(set(r['Predicted Category'] for r in results))} different predictions
"""
    
    return df, summary

def generate_and_predict():
    """Generate a random transaction and predict with all models"""
    transaction, actual_category = generate_test_transaction()
    df, summary = predict_all_models(transaction)
    
    info = f"**Generated Transaction:** {transaction}\n**Actual Category:** {actual_category}\n"
    
    return transaction, info + summary, df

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

def run_batch_test(n):
    """Run batch testing"""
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

# Create Gradio Interface
with gr.Blocks(title="Validation Models Demo - Mixed Arabic-English Dataset") as demo:
    gr.Markdown("""
    # Validation Models Demo
    ## Trained on Mixed Arabic-English Dataset (1M transactions)
    
    Models trained using Train/Validation/Test split validation approach from notebook 08.
    
    **Dataset:** mixed_arabic_english_1M.csv  
    **Training:** 70% Train / 15% Validation / 15% Test  
    **Balancing:** SMOTE applied to training set
    """)
    
    with gr.Tab("Single Prediction"):
        gr.Markdown("### Predict a Transaction")
        
        with gr.Row():
            with gr.Column():
                input_text = gr.Textbox(
                    label="Enter Transaction Description",
                    placeholder="e.g., bought coffee from Starbucks",
                    lines=3
                )
                
                model_select = gr.Dropdown(
                    choices=["All Models"] + list(models.keys()),
                    value="All Models",
                    label="Select Model"
                )
                
                predict_btn = gr.Button("Predict", variant="primary", size="lg")
            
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
            "bought coffee from Starbucks",
            "paid electricity bill",
            "uber ride to downtown",
            "purchased laptop from Amazon",
            "dinner at restaurant",
            "pharmacy medicine",
            "salary payment received"
        ]
        
        gr.Examples(
            examples=examples,
            inputs=input_text
        )
    
    with gr.Tab("Generate & Test"):
        gr.Markdown("### Generate Synthetic Test Data")
        
        generate_btn = gr.Button("Generate & Predict", variant="primary", size="lg")
        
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
    
    with gr.Tab("Batch Testing"):
        gr.Markdown("### Batch Test Multiple Transactions")
        
        num_tests = gr.Slider(
            minimum=5,
            maximum=50,
            value=10,
            step=5,
            label="Number of Tests"
        )
        
        batch_btn = gr.Button("Run Batch Test", variant="primary", size="lg")
        
        batch_output = gr.Markdown(label="Batch Test Results")
        batch_table = gr.DataFrame(label="Detailed Results")
        
        batch_btn.click(
            fn=run_batch_test,
            inputs=num_tests,
            outputs=[batch_output, batch_table]
        )
    
    with gr.Tab("Model Info"):
        gr.Markdown(f"""
        ## Validation Models Information
        
        ### Dataset Details
        - **Source:** mixed_arabic_english_1M.csv
        - **Size:** 1,000,000 transactions
        - **Languages:** Mixed Arabic-English
        - **Split:** 70% Train / 15% Validation / 15% Test
        - **Balancing:** SMOTE applied to training set
        
        ### Trained Models: {len(models)}
        - Naive Bayes
        - LightGBM
        - Random Forest (Note: Not included due to size)
        - Linear SVM
        - Logistic Regression
        
        ### Categories: {len(le.classes_)}
        {', '.join(le.classes_)}
        
        ### Training Approach
        From notebook: `08_Validation_Gradio_Pipeline.ipynb`
        
        **Validation Strategy:**
        1. Train set: Model training
        2. Validation set: Hyperparameter tuning & overfitting check
        3. Test set: Final performance evaluation
        
        ### Model Files Location
        `models/validation_models/`
        
        ### Expected Performance
        These models were trained with proper validation to prevent overfitting.
        Test accuracy should closely match validation accuracy.
        """)

# Launch the demo
if __name__ == "__main__":
    demo.launch(
        share=False,
        server_name="localhost",
        server_port=7861,
        show_error=True
    )

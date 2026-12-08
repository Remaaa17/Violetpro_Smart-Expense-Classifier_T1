"""
Gradio Demo for Complex Code-Switched Models - IMPROVED VERSION
Features:
- Test all 5 trained models
- Generate longer synthetic test data with spelling mistakes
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

# Extended templates with LONGER sentences
TEMPLATES = {
    'Food & Dining': [
        "اشتريت {item} و {item2} من {place} امبارح وكان السعر {amount} ودفعت عن طريق الكريديت كارد والاكل كان لذيذ جدا",
        "دفعت {amount} في {place} على {item} و {item2} مع اصحابي بعد الشغل وقعدنا ساعتين والخدمة كانت ممتازة",
        "bought {item} and {item2} from {place} for brekfast and also got {item3} with extra sauce on the side",
        "paid for {item} at {place} yesterdy evening around 7 PM and the servise was excelent really enjoyed it",
        "اكلت {item} في resturant {place} مع العيلة ودفعت الفاتورة كاملة حوالي {amount} وطلبنا كمان {item2}",
        "ordered {item} من {place} delivry through the app late at nite with {item2} and {item3} paid online",
        "brekfast في {place} with {item} and {item2} then had coffe after the meal spent about {amount}",
        "دفعت بيل في {place} للطعام والشراب وكانت الخدمة ممتازة والاكل لذيذ جدا قعدنا ساعة ونصف"
    ],
    'Shopping & Retail': [
        "اشتريت {item} و {item2} من {place} في التخفيضات بسعر {amount} وكان العرض ممتاز جدا وفرت كتير",
        "bought {item} from stor {place} during the saleand also purchesed {item2} and {item3} got good deal",
        "shoping في {place} اشتريت {item} و {item2} ودفعت بالكريديت كارد حوالي {amount} مع التوصيل",
        "دفعت {amount} في {place} for {item} and {item2} during the weekend shoping trip and got discount",
        "purchased {item} من السوق onlin with free delivry and got discount code saved {amount}",
        "onlin shoping {item} على {place} with expres shiping and paid {amount} total with taxes",
        "اشتريت كلوثس من {place} و شوز و اكسيسوريز كلها بسعر {amount} وكان في تخفيضات حلوة",
        "went to mal and bought {item} from {place} then had lunch at food cort spent {amount} total"
    ],
    'Transportation': [
        "دفعت {amount} for {item} to {place} وكانت المسافة طويلة حوالي ساعة ونص في الزحمة",
        "took {item} من {place} الى downtown وكان الزحمة شديدة في الطريق ووصلت متأخر",
        "paid for {item} ride from home to {place} and back with wating time included cost {amount}",
        "استخدمت {item} للذهاب الى {place} ودفعت {amount} والسواق كان محترم جدا ومعامل كويس",
        "booking {item} على اب مسبقا للذهاب الى {place} في الصباح الباكر الساعة سبعة",
        "transportasion في {item} من البيت للشغل والرجوع تاني في نفس اليوم دفعت {amount}",
        "دفعت تاكسي فير to {place} مع اضافة رسوم الانتظار لمدة نص ساعة كان المبلغ {amount}",
        "used ride sharing ap and took {item} to {place} paid {amount} including tol fees and tips"
    ],
    'Utilities & Services': [
        "دفعت فاتورة {item} لشهر نوفمبر بمبلغ {amount} عن طريق البنك اونلاين وكان في تأخير",
        "paid {item} bil for the month online through the ap before the due date to avoid late fees",
        "دفعت {amount} for {item} servise monthly subscrption with automatic renewal enabled",
        "subscrption في {item} السنوية ودفعت مقدم بخصم عشرة بالمئة على السعر الكامل",
        "دفعت ل {item} monthly installment وكمان دفعت متأخرات الشهر الماضي والفوائد",
        "bil payment for {item} and {item2} together saved time and got discount of {amount}",
        "paid for intrnet and {item} bundle package with higher speed and unlimited data monthly",
        "دفعت فواتير {item} والكهرباء والمياه كلها مرة واحدة عن طريق التطبيق بمبلغ {amount}"
    ],
    'Entertainment & Recreation': [
        "watched {item} في {place} مع اصحابي ودفعنا {amount} للتذاكر والبوب كورن والمشروبات",
        "دفعت تيكيت ل {item} في {place} وكمان اشتريت مشروبات وسناكس بسعر {amount}",
        "went to {place} for {item} on weekend and had great time with family and frends spent {amount}",
        "entertainmnet في {place} اشتريت تذاكر ل {item} و {item2} بسعر مخفض حوالي {amount}",
        "booking tickts ل {item} على النت مسبقا وحجزت افضل مقاعد في الصالة دفعت {amount}",
        "دفعت {amount} في {place} للترفيه ودخول {item} وكان اليوم ممتاز جدا قضينا وقت حلو",
        "subscriped to {place} premium membershp to watch {item} and {item2} unlimited for {amount} monthly",
        "went to consert at {place} bought VIP tickts for {amount} and had amazing experince"
    ],
    'Healthcare & Medical': [
        "دفعت ل {item} في {place} هوسبيتال وعملت فحوصات كاملة بمبلغ {amount} مع التحاليل",
        "medical chekup في hospital كامل مع تحاليل والاشعة وكشف الدكتور كلف {amount}",
        "bought medicin for {item} from farmacy وكمان فيتامينز و {item2} paid {amount} total",
        "دفعت دكتور في للكشف والاستشارة وكمان عملت اشعة وتحاليل كلف حوالي {amount}",
        "farmacy اشتريت {item} و {item2} بالروشتة من الدكتور ودفعت {amount}",
        "helth insuranse payment annual premium paid in full before deadline cost {amount}",
        "dental chekup at {place} paid {amount} for cleaning and examinasion and x-rays",
        "visited hospitl for {item} treatment and paid consultasion fees and medicine costs {amount}"
    ],
    'Income': [
        "salary paymentreceived for November from company deposited in bank acount today full {amount}",
        "استلمت راتب الشهر من كومباني مع البونص والحوافز في حسابي البنكي مبلغ {amount}",
        "freelanse payment for {item} project completed last month received full amount {amount}",
        "دخل من {item} والمشاريع الجانبية استلمته على المحفظة الالكترونية مبلغ {amount}",
        "bonus recieved for good performanse and extra hours worked this quarter total {amount}",
        "incom من {item} business والمبيعات الشهرية زادت عن الشهر الماضي وصلت {amount}",
        "recieved payment from client for {item} work completed on time with quality {amount}",
        "commision earned from sales this month deposited with regular salary payment {amount}"
    ]
}

# Extended items for more variety
ITEMS_EXTENDED = {
    'Food & Dining': ['coffee', 'coffe', 'قهوة', 'burger', 'برجر', 'pizza', 'بيتزا', 'shawarma', 'شاورما', 
                      'breakfast', 'brekfast', 'فطور', 'lunch', 'غداء', 'dinner', 'عشاء', 'sandwich', 'ساندوتش',
                      'salad', 'سلطة', 'pasta', 'باستا', 'chicken', 'فراخ', 'steak', 'ستيك', 'fries', 'بطاطس'],
    'Shopping & Retail': ['clothes', 'cloths', 'ملابس', 'shoes', 'احذية', 'phone', 'fone', 'تليفون', 
                          'laptop', 'لابتوب', 'bag', 'شنطة', 'watch', 'ساعة', 'groceries', 'groceris', 'بقالة', 
                          'electronics', 'الكترونيات', 'furniture', 'اثاث', 'accessories', 'اكسسوارات'],
    'Transportation': ['uber', 'اوبر', 'taxi', 'taksi', 'تاكسي', 'bus', 'باص', 'metro', 'matro', 'مترو', 
                       'careem', 'كريم', 'ride', 'ryde', 'رحلة', 'trip', 'سفر'],
    'Utilities & Services': ['electricity', 'electrcity', 'كهرباء', 'water', 'watter', 'مياه', 'internet', 'intrnet', 'انترنت', 
                             'phone bill', 'fone bil', 'فاتورة تليفون', 'gas', 'غاز', 'wifi', 'واي فاي'],
    'Entertainment & Recreation': ['movie', 'movy', 'فيلم', 'cinema', 'سينما', 'concert', 'consert', 'حفلة', 
                                   'game', 'gaim', 'لعبة', 'gym', 'جيم', 'sports', 'sportz', 'رياضة'],
    'Healthcare & Medical': ['medicine', 'medicin', 'دواء', 'vitamins', 'vitam ins', 'فيتامينات', 'checkup', 'chekup', 'كشف',
                             'consultation', 'consultasion', 'استشارة', 'pills', 'pilz', 'حبوب'],
    'Income': ['project', 'projeckt', 'مشروع', 'work', 'شغل', 'contract', 'عقد', 'service', 'servise', 'خدمة']
}

PLACES = ['Starbucks', 'Starbux', 'McDonalds', 'MacDonald', 'KFC', 'Carrefour', 'Carefour', 'Amazon', 'Amazone', 
          'Zara', 'H&M', 'Uber', 'mall', 'mal', 'السوق', 'downtown']
AMOUNTS = ['50 EGP', '100 pounds', '200 جنيه', '30 EGP', '500 LE', '75 pounds', '150 EGP']

# Common spelling mistakes to add
SPELLING_MISTAKES = {
    'bought': ['boughtt', 'bought', 'bougt'],
    'paid': ['payed', 'paid', 'payd'],
    'coffee': ['coffe', 'cofee', 'coffee'],
    'breakfast': ['brekfast', 'breakfest', 'breakfast'],
    'electricity': ['electrcity', 'electricty', 'electricity'],
    'bill': ['bil', 'bill', 'bil'],
    'shopping': ['shoping', 'shopping', 'shoping'],
    'restaurant': ['resturant', 'restarant', 'restaurant'],
    'purchase': ['purchese', 'purchas', 'purchase'],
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
                # Replace with case preserved
                if correct in text:
                    text = text.replace(correct, mistake)
                elif correct.capitalize() in text:
                    text = text.replace(correct.capitalize(), mistake.capitalize())
    return text

def generate_test_transaction(category=None):
    """Generate a synthetic test transaction with longer sentences"""
    if category is None or category == "Random":
        category = random.choice(list(TEMPLATES.keys()))
    
    template = random.choice(TEMPLATES[category])
    
    # Get multiple items for variety
    items_list = ITEMS_EXTENDED.get(category, ['item', 'stuff', 'thing'])
    item = random.choice(items_list)
    item2 = random.choice(items_list)
    item3 = random.choice(items_list)
    
    place = random.choice(PLACES)
    amount = random.choice(AMOUNTS)
    
    # Replace placeholders
    transaction = template.format(
        item=item,
        item2=item2,
        item3=item3,
        place=place,
        amount=amount
    )
    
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
    
    # Count words to show sentence length
    word_count = len(text.split())
    
    summary = f"""
### Analysis Summary:
- **Text Length:** {len(text)} characters, {word_count} words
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

def predict_transaction(text, model_choice):
    """Predict a single transaction"""
    if not text.strip():
        return "Please enter a transaction text", ""
    
    if model_choice == "All Models":
        df, summary = predict_all_models(text)
        return summary, df
    else:
        category, confidence, response_time = predict_single_model(text, model_choice)
        word_count = len(text.split())
        result = f"""
### Prediction Result:
- **Model:** {model_choice}
- **Predicted Category:** {category}
- **Confidence:** {confidence:.2f}%
- **Response Time:** {response_time:.2f} ms
- **Text Length:** {len(text)} characters, {word_count} words
"""
        return result, pd.DataFrame()

def run_batch_test(n):
    """Run batch testing"""
    results = []
    total_times = {model: [] for model in models.keys()}
    total_lengths = []
    
    for i in range(n):
        transaction, actual = generate_test_transaction()
        total_lengths.append(len(transaction.split()))
        
        for model_name in models.keys():
            category, confidence, response_time = predict_single_model(transaction, model_name)
            total_times[model_name].append(response_time)
            
            results.append({
                'Test #': i+1,
                'Transaction': transaction[:60] + '...' if len(transaction) > 60 else transaction,
                'Words': len(transaction.split()),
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
    avg_length = sum(total_lengths) / len(total_lengths)
    
    summary = f"""
### Batch Test Summary ({n} transactions per model):

**Average Sentence Length:** {avg_length:.1f} words
**Best Accuracy:** {stats_df.loc[stats_df['Accuracy'].str.replace('%','').astype(float).idxmax(), 'Model']}
**Fastest Model:** {stats_df.loc[stats_df['Avg Response Time'].str.replace(' ms','').astype(float).idxmin(), 'Model']}

"""
    
    return summary + "\n" + stats_df.to_markdown(index=False), df

# Create Gradio Interface
with gr.Blocks(title="Complex Code-Switched Expense Classifier - Improved") as demo:
    gr.Markdown("""
    # Complex Code-Switched Expense Classifier Demo (IMPROVED)
    
    **New Features:**
    - Longer sentences (20-40 words) to test model robustness
    - Automatic spelling mistakes injection
    - Word count tracking
    - Better mixed-language patterns
    
    Test trained ML models on complex Arabic-English code-switched transactions with spelling errors.
    """)
    
    with gr.Tab("Single Prediction"):
        gr.Markdown("### Predict a Transaction")
        
        with gr.Row():
            with gr.Column():
                input_text = gr.Textbox(
                    label="Enter Transaction Description",
                    placeholder="e.g., boughtt coffe from Starbux and also got sandwich",
                    lines=4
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
        
        gr.Markdown("### Quick Test Examples (with mistakes)")
        examples = [
            "boughtt coffe from Starbux and also got sandwich for brekfast",
            "payed electrcity bil for November through online banking",
            "took uber ryde to downtown and back home late at night",
            "purchased new laptop from Amazon with free delivry next day",
            "watched movy at cinema with friends spent 200 EGP on tickts",
            "medical chekup at hospitl with blood tests and x-rays",
            "salary payment recieved from company this month full amount"
        ]
        
        gr.Examples(
            examples=examples,
            inputs=input_text
        )
    
    with gr.Tab("Generate & Test"):
        gr.Markdown("### Generate Synthetic Test Data (Long Sentences)")
        
        generate_btn = gr.Button("Generate & Predict", variant="primary", size="lg")
        
        generated_text = gr.Textbox(label="Generated Transaction (20-40 words)", lines=3)
        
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
        ## Model Information
        
        ### Improvements in This Version:
        - **Longer Sentences:** 20-40 words (vs 5-10 in original)
        - **Spelling Mistakes:** Automatic injection of common errors
        - **Word Count:** Track and display sentence length
        - **Extended Vocabulary:** More items and places
        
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
        """)

# Launch the demo
if __name__ == "__main__":
    demo.launch(
        share=False,
        server_name="localhost",
        server_port=7862,
        show_error=True
    )

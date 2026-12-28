# Smart Expense Classifier: Flutter app

Classifies expenses written or spoken in Arabic, English or both. It does what the live page of the dashboard does, without the story, and it keeps the user's expenses on the phone.

## Run

```bash
flutter pub get
flutter test
flutter run            # or: flutter run -d chrome
```

The app uses the API on Hugging Face for online help. For another server: `flutter run --dart-define=API=http://192.168.1.5:8000`

## What it does

- **Write or say** an expense. Tap the language button to switch the microphone between Arabic and English.
- **Several expenses** in one sentence: tap one to see its steps.
- **Fixes spelling** and shows what it changed.
- **Shows every step**: text, spelling, language, our model, help, answer, and how long it took.
- **Asks for details** when the text does not say what the money was for ("paid 200").
- **Saves expenses on the phone**: it reads the amount and currency from the sentence ("دفعت 200 جنيه" gives 200 EGP), and the user can change them before saving. Nothing is sent anywhere.
- **History**: every saved expense, by day. Tap one to change its text, amount, category or date, or to delete it with Undo.
- **Summary**: spending of each month in EGP, per category, with one monthly budget. Income and other currencies are not counted as spending.
- **Learns from the user**: when the user picks another category, the app uses it the next time the same sentence comes, even with another amount.
- **Online help**: the phone answers first, with no internet. Only when it is not sure, or the text was spoken, it asks the API, which can use the LLMs. If the server does not answer, the app says so and keeps the answer of the phone. The app asks before it sends the first sentence, and the user can turn this off. The Groq key stays on the server.

## Files

| File | Job |
|---|---|
| `lib/main.dart` | App, header and the three tabs |
| `lib/screens/classify_screen.dart` | Classify: input, result, steps and saving |
| `lib/screens/history_screen.dart` | History of saved expenses |
| `lib/screens/edit_expense_screen.dart` | Changes or deletes a saved expense |
| `lib/screens/summary_screen.dart` | Month totals, categories and budget |
| `lib/money.dart` | Reads the amount and currency from a sentence |
| `lib/expense_store.dart` | Saved expenses, corrections, budget and a backup (with `shared_preferences`) |
| `lib/voice_button.dart` | Microphone and its language |
| `lib/online_help.dart` | Asks the API |
| `lib/expense_classifier.dart` | Spelling, splitting, TF-IDF and Logistic Regression in Dart |
| `lib/app_theme.dart`, `lib/widgets.dart` | Identity: navy and gold on a light page, logo, cards, rings, bars and motion |
| `lib/spending_chart.dart` | The weeks of a month as blocks, in Summary |
| `assets/expense_model.json` | The model (1 MB), made by `python -m scripts.export_mobile_model` |

The app model uses the same training data as the API model with fewer features. It scores 92.0% on the 199 new handwritten sentences. `flutter test` checks that the app gives the same answers as Python.

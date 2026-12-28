# Smart Expense Classifier: Flutter app

Classifies an expense written in Arabic, English or both. Works offline: the model runs on the phone.

## Run

```bash
flutter pub get
flutter test
flutter run            # or: flutter run -d chrome
```

## How it works

| File | Job |
|---|---|
| `lib/main.dart` | App, header and the two tabs |
| `lib/screens/classify_screen.dart` | Type an expense, see its category |
| `lib/screens/story_screen.dart` | The story of the project in seven interactive pages |
| `lib/data/story.dart` | The numbers of the story |
| `lib/app_theme.dart`, `lib/widgets.dart` | Identity: navy, gold, logo, bars and motion |
| `lib/expense_classifier.dart` | Spelling, normalisation, TF-IDF and Logistic Regression in Dart |
| `assets/expense_model.json` | The model (0.7 MB), made by `python -m scripts.export_mobile_model` |

The app model uses the same training data as the API model with fewer features. It scores 92.5% on the 199 new handwritten sentences. `flutter test` checks that the app gives the same answers as Python.

If the text does not say what the money was for ("paid 200"), the app shows no category and asks for more details, in Arabic or English. The rule, words and messages are the same as in the API.

When the model is less than 70% sure, the app asks the user to check the category. The LLM fallback is only in the API, because it needs internet and a secret key.

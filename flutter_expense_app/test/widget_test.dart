import 'package:expense_classifier_app/expense_classifier.dart';
import 'package:expense_classifier_app/main.dart';
import 'package:expense_classifier_app/online_help.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

Future<List<Prediction>?> _noInternet(String _, {required bool voice}) async =>
    null;

Future<void> classify(
  WidgetTester tester,
  String text, {
  AskOnline askOnline = _noInternet,
}) async {
  tester.view.physicalSize = const Size(1080, 6000); // everything is visible
  addTearDown(tester.view.reset);
  await tester.runAsync(() async {
    await tester.pumpWidget(MyApp(askOnline: askOnline));
    await Future<void>.delayed(const Duration(seconds: 1)); // the model loads
  });
  await tester.pump();
  await tester.enterText(find.byType(TextField), text);
  await tester.pump();
  await tester.tap(find.widgetWithText(FilledButton, 'Classify'));
  await tester.pumpAndSettle();
  expect(tester.takeException(), isNull);
}

void main() {
  testWidgets('classifies an expense and shows the steps', (tester) async {
    await classify(tester, 'payed electricity bill');

    expect(find.text('Utilities & Services'), findsWidgets);
    expect(find.text('How it was found'), findsOneWidget);
    expect(find.text('payed → paid'), findsOneWidget);
    expect(find.text('Not needed'), findsOneWidget);
    expect(find.textContaining(' ms on the phone'), findsOneWidget);
  });

  testWidgets('keeps the examples after an answer', (tester) async {
    await classify(tester, 'payed electricity bill');

    expect(find.text('Try another one'), findsOneWidget);
    await tester.tap(find.text('uber ride to airprot'));
    await tester.pumpAndSettle();
    expect(find.text('airprot → airport'), findsOneWidget);
  });

  testWidgets('says when the server does not answer', (tester) async {
    await classify(tester, 'دفعت 200 للراجل اللي صلح المواسير');

    expect(find.textContaining('The server did not answer'), findsOneWidget);
    expect(find.text('No help'), findsOneWidget);
  });

  testWidgets('writes Arabic from right to left', (tester) async {
    TextDirection? direction() =>
        tester.widget<TextField>(find.byType(TextField)).textDirection;

    await classify(tester, 'دفعت 100 جنيه في Starbucks');
    expect(direction(), TextDirection.rtl);
    await classify(tester, 'Starbucks قهوة');
    expect(direction(), TextDirection.ltr);
  });

  testWidgets('shows every expense and the steps of each one', (tester) async {
    await classify(tester, 'lunch at KFC, uber home');

    expect(find.text('2 expenses found'), findsOneWidget);
    await tester.tap(find.text('uber home'));
    await tester.pumpAndSettle();
    expect(find.text('uber home'), findsNWidgets(2)); // the choice and step 1
  });

  testWidgets('asks for details when the text is not clear', (tester) async {
    await classify(tester, 'paid 200');

    expect(find.text('Add details'), findsOneWidget);
    expect(find.textContaining('Please add more details'), findsOneWidget);
    expect(find.textContaining('%'), findsNothing); // no guess is shown
  });

  testWidgets('uses the online answer when the phone is not sure', (
    tester,
  ) async {
    final asked = <String>[];
    Future<List<Prediction>?> online(String text, {required bool voice}) async {
      asked.add(text);
      return readAnswer('''{"expenses": [{
        "original_text": "$text", "corrected_text": "$text",
        "corrections_made": [], "spelling_source": "none",
        "category": "Utilities & Services", "message": null,
        "model_category": "Transportation", "confidence": 0.36,
        "language": "arabic", "llm_status": "corrected",
        "processing_time_ms": 812.4,
        "top_3_predictions": [{"category": "Transportation", "confidence": 0.36}]
      }]}''');
    }

    const text = 'دفعت 200 للراجل اللي صلح المواسير';
    await classify(tester, text, askOnline: online);
    expect(asked, [text]);
    expect(find.text('LLM corrected it'), findsOneWidget);
    expect(find.text('812 ms on the server'), findsOneWidget);

    await classify(tester, 'uber to the airport', askOnline: online);
    expect(asked, [text]); // the phone was sure: nothing was sent
  });
}

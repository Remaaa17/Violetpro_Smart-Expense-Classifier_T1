import 'package:expense_classifier_app/main.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

Future<void> openApp(WidgetTester tester) async {
  await tester.runAsync(() async {
    await tester.pumpWidget(const MyApp());
    await Future<void>.delayed(const Duration(seconds: 1)); // the model loads
  });
  await tester.pump();
}

void main() {
  testWidgets('classifies a typed expense', (tester) async {
    await openApp(tester);
    await tester.enterText(find.byType(TextField), 'دفعت فاتورة الكهرباء');
    await tester.pump();
    await tester.tap(find.widgetWithText(FilledButton, 'Classify'));
    await tester.pumpAndSettle();

    expect(find.text('Utilities & Services'), findsWidgets);
  });

  testWidgets('asks for details instead of guessing', (tester) async {
    await openApp(tester);
    await tester.enterText(find.byType(TextField), 'paid 200');
    await tester.pump();
    await tester.tap(find.widgetWithText(FilledButton, 'Classify'));
    await tester.pumpAndSettle();

    expect(find.textContaining('Please add more details'), findsOneWidget);
    expect(find.textContaining('%'), findsNothing); // no guess is shown
  });

  testWidgets('the story goes to the last page', (tester) async {
    await openApp(tester);
    await tester.tap(find.text('Story'));
    await tester.pumpAndSettle();
    expect(find.text('1 / 7'), findsOneWidget);

    for (var page = 2; page <= 7; page++) {
      await tester.tap(find.widgetWithText(FilledButton, 'Next'));
      await tester.pumpAndSettle();
      expect(find.text('$page / 7'), findsOneWidget);
      expect(tester.takeException(), isNull);
    }
  });
}

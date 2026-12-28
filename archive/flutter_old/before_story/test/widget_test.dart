import 'package:expense_classifier_app/main.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('typing an expense and pressing Classify shows the category', (
    tester,
  ) async {
    await tester.runAsync(() async {
      await tester.pumpWidget(const MyApp());
      await Future<void>.delayed(const Duration(seconds: 1)); // the model loads
    });
    await tester.pump();

    await tester.enterText(find.byType(TextField), 'دفعت فاتورة الكهرباء');
    await tester.pump();
    await tester.tap(find.text('Classify Transaction'));
    await tester.pump(const Duration(seconds: 1));

    expect(find.text('Top 3 Predictions'), findsOneWidget);
    expect(find.text('Utilities & Services'), findsWidgets);
  });
}

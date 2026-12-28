import 'dart:convert';
import 'dart:io';

import 'package:expense_classifier_app/expense_classifier.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  final classifier = ExpenseClassifier(
    File('assets/expense_model.json').readAsStringSync(),
  );

  test('gives the same answers as the Python model', () {
    final cases = json.decode(
      File('test/python_answers.json').readAsStringSync(),
    ) as List;
    for (final c in cases) {
      final result = classifier.predict(c['text']);
      expect(result.category, c['category'], reason: c['text']);
      expect(
        result.confidence,
        closeTo(c['confidence'], 0.002),
        reason: c['text'],
      );
    }
  });

  test('keeps the English words of a mixed sentence', () {
    final result = classifier.predict('جددت اشتراك Netflix الشهر ده');
    expect(result.language, 'Mixed');
    expect(result.category, 'Entertainment & Recreation');
  });

  test('asks for details when nothing says what was paid for', () {
    for (final text in ['paid 200', 'hello', '???', 'asdfgh', 'I bought something']) {
      expect(classifier.predict(text).message, contains('details'), reason: text);
    }
    for (final text in ['دفعت 200', 'اشتريت حاجة', 'صرفت فلوس كتير']) {
      expect(classifier.predict(text).message, contains('تفاصيل'), reason: text);
    }
  });

  test('never stops a clear sentence', () {
    final cases = json.decode(
      File('test/python_answers.json').readAsStringSync(),
    ) as List;
    expect([
      for (final c in cases)
        if (classifier.predict(c['text']).message != null) c['text'],
    ], isEmpty);
  });

  test('is not sure about empty or unknown text', () {
    expect(classifier.predict('').isSure, isFalse);
    expect(classifier.predict('zzzz').isSure, isFalse);
  });
}

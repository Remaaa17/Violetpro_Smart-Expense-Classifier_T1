import 'dart:convert';
import 'dart:io';

import 'package:expense_classifier_app/expense_classifier.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  final classifier = ExpenseClassifier(
    File('assets/expense_model.json').readAsStringSync(),
  );

  test('gives the same answers as Python', () {
    final cases = json.decode(
      File('test/python_answers.json').readAsStringSync(),
    ) as List;
    for (final c in cases) {
      final found = classifier.predictAll(c['text']);
      final expected = c['expenses'] as List;
      expect(found.length, expected.length, reason: c['text']);
      for (final (i, p) in found.indexed) {
        expect(p.text, expected[i]['text'], reason: c['text']);
        expect(p.correctedText, expected[i]['corrected'], reason: c['text']);
        expect(p.category, expected[i]['category'], reason: c['text']);
        expect(p.message, expected[i]['message'], reason: c['text']);
        expect(
          p.confidence,
          closeTo(expected[i]['confidence'], 0.002),
          reason: c['text'],
        );
      }
    }
  });

  test('finds several expenses and fixes the spelling', () {
    final found = classifier.predictAll(
      'bought fruits and vegatiables, then uber home',
    );
    expect(found.map((p) => p.category), ['Food & Dining', 'Transportation']);
    expect(found.first.corrections, ['vegatiables → vegetables']);
  });

  test('keeps the English words of a mixed sentence', () {
    final result = classifier.predict('جددت اشتراك Netflix الشهر ده');
    expect(result.language, 'Mixed');
    expect(result.category, 'Entertainment & Recreation');
  });

  test('asks for details when nothing says what was paid for', () {
    for (final text in [
      '',
      'zzzz',
      'paid 200',
      'hello',
      '???',
      'asdfgh',
      'I bought something',
    ]) {
      final result = classifier.predictAll(text).single;
      expect(result.category, isNull, reason: text);
      expect(result.isSure, isFalse, reason: text);
      expect(result.message, contains('details'), reason: text);
    }
    for (final text in ['دفعت 200', 'اشتريت حاجة', 'صرفت فلوس كتير']) {
      expect(
        classifier.predict(text).message,
        contains('تفاصيل'),
        reason: text,
      );
    }
  });
}

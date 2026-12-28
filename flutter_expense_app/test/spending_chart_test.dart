import 'package:expense_classifier_app/expense_store.dart';
import 'package:expense_classifier_app/spending_chart.dart';
import 'package:expense_classifier_app/widgets.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  ExpenseStore store() => ExpenseStore(save: (_) async {});
  void add(ExpenseStore s, double? amount, DateTime date,
      {String category = 'Food & Dining', String currency = 'EGP'}) {
    final e = s.add(
        text: 'x',
        category: category,
        modelCategory: category,
        amount: amount,
        currency: currency);
    s.update(e,
        text: 'x',
        category: category,
        amount: amount,
        currency: currency,
        date: date);
  }

  test('adds the spending of each week of the month', () {
    final s = store();
    add(s, 100, DateTime(2026, 12, 1));
    add(s, 50, DateTime(2026, 12, 7, 23, 59));
    add(s, 30, DateTime(2026, 12, 8));
    add(s, 20, DateTime(2026, 12, 31));
    add(s, 999, DateTime(2026, 11, 30)); // another month
    add(s, 999, DateTime(2026, 12, 2), category: 'Income');
    add(s, 999, DateTime(2026, 12, 2), currency: 'USD');
    add(s, null, DateTime(2026, 12, 2));
    expect(spentByWeek(s, DateTime(2026, 12)), [150, 30, 0, 0, 20]);
  });

  test('February has four weeks, or five in a leap year', () {
    expect(spentByWeek(store(), DateTime(2026, 2)), hasLength(4));
    expect(spentByWeek(store(), DateTime(2028, 2)), hasLength(5));
  });

  test('a block is a round amount and the highest week has 5 at most', () {
    expect(blockAmount(1700), 500);
    expect(blockAmount(100), 20);
    expect(blockAmount(0.3), 0.1);
    for (final top in [1.0, 7.0, 99.0, 1234.0, 80000.0]) {
      expect(blocksFor(top, blockAmount(top)), inInclusiveRange(1, 5));
    }
    expect(blocksFor(1, 500), 1); // a small amount is still visible
    expect(blocksFor(0, 500), 0);
  });

  testWidgets('the ring says its value and stays inside 0 to 1',
      (tester) async {
    await tester.pumpWidget(const MaterialApp(
      home: Center(
        child: RingPill(value: 1.4, label: 'Budget used', child: Text('x')),
      ),
    ));
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
    expect(tester.getSemantics(find.byType(RingPill)).value, '100%');
  });
}

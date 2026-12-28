import 'package:expense_classifier_app/expense_store.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  test('keeps expenses, corrections and the budget after a restart', () async {
    String? file;
    final store = ExpenseStore(save: (data) async => file = data);
    final day = DateTime(2026, 12, 20);
    store.add(
      text: 'دفعت 200 للراجل اللي صلح المواسير',
      category: 'Utilities & Services',
      modelCategory: 'Transportation',
      amount: 200,
      currency: 'EGP',
      date: day,
    );
    store.add(
      text: 'salary',
      category: 'Income',
      modelCategory: 'Income',
      amount: 9000,
      currency: 'EGP',
      date: day,
    );
    store.setBudget(3000);

    expect(store.correctionFor('دفعت 150 للراجل اللي صلح المواسير'),
        'Utilities & Services');
    expect(store.spent(day),
        {'Utilities & Services': 200}); // income is not spending

    await store.written;
    final again = ExpenseStore(saved: file, save: (_) async {});
    expect(again.expenses.length, 2);
    expect(again.budget, 3000);
  });

  Expense add(ExpenseStore store, String text, DateTime date) => store.add(
        text: text,
        category: 'Shopping & Retail',
        modelCategory: 'Shopping & Retail',
        amount: 10,
        currency: 'EGP',
        date: date,
      );

  group('when the saved file cannot be read', () {
    Future<(ExpenseStore, SharedPreferences)> open() async {
      final prefs = await SharedPreferences.getInstance();
      return (await ExpenseStore.open(prefs), prefs);
    }

    test('opens the backup and keeps the broken file', () async {
      SharedPreferences.setMockInitialValues({});
      var (store, prefs) = await open();
      add(store, 'first', DateTime(2026, 12, 1));
      add(store, 'second', DateTime(2026, 12, 2));
      await store.written;
      await prefs.setString('expenses', '{"expenses": [{"id"');

      (store, prefs) = await open();
      expect(store.expenses.map((e) => e.text), ['first']); // one change behind
      expect(store.problem, StoreProblem.restored);
      final broken =
          prefs.getKeys().singleWhere((k) => k.startsWith('expenses_broken'));
      expect(prefs.getString(broken), '{"expenses": [{"id"');

      (store, prefs) = await open(); // the repair itself is saved
      expect(store.problem, isNull);
      expect(store.expenses.length, 1);
    });

    test('keeps the broken file when there is no backup', () async {
      SharedPreferences.setMockInitialValues({'expenses': 'broken'});
      final (store, prefs) = await open();
      expect(store.problem, StoreProblem.empty);
      add(store, 'new', DateTime(2026, 12, 1));
      await store.written;
      expect(
          [for (final k in prefs.getKeys()) prefs.get(k)], contains('broken'));
    });
  });

  test('a changed date moves the expense to its place', () {
    final store = ExpenseStore(save: (_) async {});
    add(store, 'old', DateTime(2026, 12, 1));
    add(store, 'middle', DateTime(2026, 12, 10));
    final last = add(store, 'new', DateTime(2026, 12, 20));
    store.update(last,
        text: 'new',
        category: 'Food & Dining',
        amount: 99,
        currency: 'USD',
        date: DateTime(2026, 12, 5));
    expect(store.expenses.map((e) => e.text), ['middle', 'new', 'old']);
    expect((last.amount, last.currency), (99, 'USD'));
    expect(store.correctionFor('new'), 'Food & Dining');
  });

  test('one failed save does not stop the next one', () async {
    var tries = 0;
    String? file;
    final store = ExpenseStore(save: (data) async {
      if (++tries == 1) throw Exception('the phone is full');
      file = data;
    });
    add(store, 'first', DateTime(2026, 12, 1));
    add(store, 'second', DateTime(2026, 12, 2));
    await store.written;
    expect(ExpenseStore(saved: file, save: (_) async {}).expenses.length, 2);
  });
}

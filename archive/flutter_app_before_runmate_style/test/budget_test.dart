import 'package:expense_classifier_app/budget.dart';
import 'package:expense_classifier_app/expense_store.dart';
import 'package:expense_classifier_app/money_advice.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  final today = DateTime(2026, 12, 22); // a Tuesday, 9 days left

  test('says on which day a budget will be passed', () {
    final s = budgetStatus('Food & Dining', 1500, 1400, today);
    expect(s.state, BudgetState.soon);
    expect(
        budgetMessage(s, today),
        'At this rate you will pass your Food & Dining budget on '
        'Thursday 24 December. 100 EGP left.');
  });

  test('on track and over', () {
    expect(budgetStatus(monthlyBudget, 5000, 2000, today).state,
        BudgetState.onTrack);
    expect(
        budgetMessage(budgetStatus('Transportation', 500, 650, today), today),
        'You passed your Transportation budget by 150 EGP.');
    expect(daysLeftInMonth(today), 9);
  });

  group('can I afford it', () {
    late ExpenseStore store;
    setUp(() {
      store = ExpenseStore(save: (_) async {});
      for (final (text, category, amount) in [
        ('salary', 'Income', 9000.0),
        ('groceries', 'Food & Dining', 1400.0),
        ('uber', 'Transportation', 300.0),
      ]) {
        store.add(
            text: text,
            category: category,
            modelCategory: category,
            amount: amount,
            currency: 'EGP',
            date: DateTime(2026, 12, 10));
      }
    });

    test('uses the income when there are no budgets', () {
      final a = localAdvice('can I afford a 900 EGP jacket', store, today);
      expect(a.verdict, Verdict.yes);
      expect(a.text, contains('6,400 EGP'));
    });

    test('the tightest budget decides', () {
      store.setBudget(2500);
      store.setCategoryBudget('Food & Dining', 1500);
      expect(
          localAdvice('200 EGP dinner?', store, today,
                  category: 'Food & Dining')
              .verdict,
          Verdict.no);
      expect(localAdvice('a 600 EGP jacket?', store, today).verdict,
          Verdict.careful);
    });

    test('other currencies are not guessed', () {
      expect(localAdvice('50 dollars?', store, today).verdict, Verdict.unknown);
    });

    test('the facts for the LLM have no expense texts', () {
      final facts = moneyFacts(store, today);
      expect(facts['income_this_month'], 9000);
      expect(facts.toString(), isNot(contains('groceries')));
    });
  });
}

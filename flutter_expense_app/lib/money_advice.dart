/// Answers questions such as "Can I afford a 900 EGP jacket?" from the user's
/// own numbers, on the phone. The LLM only explains these numbers.
library;

import 'budget.dart';
import 'expense_store.dart';
import 'money.dart';

enum Verdict { yes, careful, no, unknown, info }

class Advice {
  const Advice(this.verdict, this.text);

  final Verdict verdict;
  final String text;
}

/// This month's totals, the only data that may leave the phone. No expense texts.
Map<String, dynamic> moneyFacts(ExpenseStore store, DateTime today) {
  final spent = store.spent(today);
  final total = spent.values.fold<double>(0, (sum, v) => sum + v);
  return {
    'today': '${today.year}-${today.month}-${today.day}',
    'currency': ExpenseStore.spending,
    'days_left_in_month': daysLeftInMonth(today),
    'spent_this_month': total,
    'average_spent_per_day': total / today.day,
    'spent_by_category': spent,
    'income_this_month': store.income(today),
    'budgets': [
      for (final b in store.budgets(today))
        {
          'name': b.name,
          'budget': b.budget,
          'spent': b.spent,
          'left': b.left,
          'state': b.state.name,
          if (b.passDate != null)
            'passed_on': '${b.passDate!.month}-${b.passDate!.day}',
        },
    ],
  };
}

/// The answer from the numbers alone. [category] is what the question is
/// about, when the model is sure.
Advice localAdvice(
  String question,
  ExpenseStore store,
  DateTime today, {
  String? category,
}) {
  final money = (double v) => '${formatAmount(v)} ${ExpenseStore.spending}';
  final spent = store.spent(today);
  final total = spent.values.fold<double>(0, (sum, v) => sum + v);
  final budgets = store.budgets(today);
  final asked = findAmount(question);

  if (asked == null) {
    if (total == 0) {
      return const Advice(
        Verdict.unknown,
        'No spending with an amount this month yet. Save a few expenses first.',
      );
    }
    final top = spent.entries.reduce((a, b) => a.value >= b.value ? a : b);
    final warnings = [
      for (final b in budgets)
        if (b.state != BudgetState.onTrack) budgetMessage(b, today),
    ];
    return Advice(
        Verdict.info,
        [
          'This month you spent ${money(total)}. Most of it went to ${top.key} '
              '(${money(top.value)}).',
          ...warnings.take(2),
        ].join(' '));
  }
  if (asked.currency != ExpenseStore.spending) {
    return const Advice(
      Verdict.unknown,
      'Your totals are in EGP, so I can only compare an amount in EGP.',
    );
  }

  // The tightest limit decides: the category budget, the monthly budget, or
  // the income left when there is no budget.
  final limits = <(String, double)>[
    for (final b in budgets)
      if (b.name == monthlyBudget || b.name == category)
        (
          b.name == monthlyBudget
              ? 'in your monthly budget'
              : 'in your ${b.name} budget',
          b.left
        ),
    if (budgets.isEmpty && store.income(today) > 0)
      ('from the money you received this month', store.income(today) - total),
  ];
  if (limits.isEmpty) {
    return const Advice(
      Verdict.unknown,
      'I cannot tell yet: set a monthly budget in Summary, or save your '
      'income, so I can compare.',
    );
  }
  final (name, left) = limits.reduce((a, b) => a.$2 <= b.$2 ? a : b);
  final amount = asked.amount;
  if (amount > left) {
    return Advice(
      Verdict.no,
      'Not this month. ${money(amount)} is ${money(amount - left)} more than '
      'what is left $name (${money(left < 0 ? 0 : left)}).',
    );
  }
  final after = left - amount;
  final days = daysLeftInMonth(today);
  final usual = (total / today.day * days).roundToDouble();
  if (days > 0 && after < usual) {
    return Advice(
      Verdict.careful,
      'Yes, but carefully. After ${money(amount)}, you have ${money(after)} '
      'left $name for the $days days left, and at your usual pace you spend '
      'about ${money(usual)} in that time.',
    );
  }
  return Advice(
    Verdict.yes,
    'Yes. After ${money(amount)}, you still have ${money(after)} left $name '
    'for the $days days left this month.',
  );
}

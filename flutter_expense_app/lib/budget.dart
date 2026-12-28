/// How each budget is going this month, and when it will be passed at the
/// current pace. Works on the phone only.
library;

import 'money.dart';

/// The name of the whole-month budget, beside the category budgets.
const monthlyBudget = 'Monthly budget';

enum BudgetState { onTrack, soon, over }

class BudgetStatus {
  const BudgetStatus({
    required this.name,
    required this.budget,
    required this.spent,
    required this.state,
    this.passDate,
  });

  /// [monthlyBudget] or a category.
  final String name;
  final double budget;
  final double spent;
  final BudgetState state;

  /// When it will be passed at this pace, only for [BudgetState.soon].
  final DateTime? passDate;

  double get left => budget - spent;
  double get used => budget <= 0 ? 0 : spent / budget;
}

/// Spending so far this month, kept at the same pace to the month's end.
BudgetStatus budgetStatus(
  String name,
  double budget,
  double spent,
  DateTime today,
) {
  BudgetStatus status(BudgetState state, [DateTime? pass]) => BudgetStatus(
        name: name,
        budget: budget,
        spent: spent,
        state: state,
        passDate: pass,
      );
  if (spent > budget) return status(BudgetState.over);
  final perDay = spent / today.day;
  if (perDay <= 0) return status(BudgetState.onTrack);
  // The first day on which the total goes above the budget.
  final days = ((budget - spent) / perDay).floor() + 1;
  final pass = DateTime(today.year, today.month, today.day + days);
  return pass.month == today.month
      ? status(BudgetState.soon, pass)
      : status(BudgetState.onTrack);
}

const _days = [
  'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday',
];
const _months = [
  'January', 'February', 'March', 'April', 'May', 'June', 'July',
  'August', 'September', 'October', 'November', 'December',
];

/// "tomorrow" or "on Thursday 24 December".
String _when(DateTime date, DateTime today) {
  final tomorrow = DateTime(today.year, today.month, today.day + 1);
  if (date == tomorrow) return 'tomorrow';
  return 'on ${_days[date.weekday - 1]} ${date.day} ${_months[date.month - 1]}';
}

/// One sentence for the user, such as "At this rate you will pass your
/// Food & Dining budget on Thursday 24 December."
String budgetMessage(BudgetStatus s, DateTime today, {String currency = 'EGP'}) {
  final which =
      s.name == monthlyBudget ? 'your monthly budget' : 'your ${s.name} budget';
  final money = (double v) => '${formatAmount(v)} $currency';
  return switch (s.state) {
    BudgetState.over => 'You passed $which by ${money(-s.left)}.',
    BudgetState.soon => 'At this rate you will pass $which '
        '${_when(s.passDate!, DateTime(today.year, today.month, today.day))}. '
        '${money(s.left)} left.',
    BudgetState.onTrack => '${money(s.left)} left in $which. You are on track.',
  };
}

/// Days after today until the month ends.
int daysLeftInMonth(DateTime today) =>
    DateTime(today.year, today.month + 1, 0).day - today.day;

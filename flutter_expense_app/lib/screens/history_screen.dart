import 'package:flutter/material.dart';

import '../app_theme.dart';
import '../expense_store.dart';
import '../money.dart';
import '../widgets.dart';
import 'edit_expense_screen.dart';

/// Every saved expense, newest first. Tap one to change or delete it.
class HistoryScreen extends StatelessWidget {
  const HistoryScreen({
    super.key,
    required this.store,
    required this.categories,
  });

  final ExpenseStore store;
  final List<String> categories;

  @override
  Widget build(BuildContext context) {
    final expenses = store.expenses;
    if (expenses.isEmpty) {
      return const _Empty(
        'No expenses yet',
        'Classify an expense, then tap Save.',
      );
    }
    return Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 600),
        child: ListView.builder(
          padding: screenPadding(context),
          itemCount: expenses.length,
          itemBuilder: (context, index) {
            final e = expenses[index];
            final newDay =
                index == 0 || !_sameDay(expenses[index - 1].date, e.date);
            return Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                if (index == 0) ...[
                  const Text('Your expenses', style: Brand.heading),
                  Text(
                    '${expenses.length} saved. Tap one to change it.',
                    style: const TextStyle(color: Brand.muted),
                  ),
                  const SizedBox(height: 18),
                ],
                if (newDay)
                  Padding(
                    padding:
                        EdgeInsets.only(top: index == 0 ? 0 : 14, bottom: 8),
                    child: Text(
                      dayName(e.date),
                      style: Brand.section,
                    ),
                  ),
                _Row(e, onTap: () => _edit(context, e)),
              ],
            );
          },
        ),
      ),
    );
  }

  Future<void> _edit(BuildContext context, Expense expense) async {
    final messenger = ScaffoldMessenger.of(context);
    final delete = await Navigator.of(context).push<bool>(
      MaterialPageRoute(
        builder: (_) => EditExpenseScreen(
          expense: expense,
          store: store,
          categories: categories,
        ),
      ),
    );
    if (delete != true) return;
    final at = store.delete(expense);
    messenger.showSnackBar(
      SnackBar(
        content: const Text('Expense deleted'),
        action: SnackBarAction(
          label: 'Undo',
          onPressed: () => store.restore(expense, at),
        ),
      ),
    );
  }
}

class _Row extends StatelessWidget {
  const _Row(this.expense, {required this.onTap});

  final Expense expense;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final e = expense;
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Material(
        color: Brand.card,
        borderRadius: BorderRadius.circular(28),
        clipBehavior: Clip.antiAlias,
        child: ListTile(
          onTap: onTap,
          contentPadding:
              const EdgeInsets.symmetric(horizontal: 14, vertical: 6),
          leading: CircleAvatar(
            radius: 24,
            backgroundColor: Brand.categoryColor(e.category),
            child: Icon(Brand.categoryIcon(e.category), color: Brand.navy),
          ),
          title: Text(e.text, textDirection: directionOf(e.text)),
          subtitle:
              Text(e.category, style: const TextStyle(color: Brand.muted)),
          trailing: Text(
            e.amount == null
                ? 'No amount'
                : '${formatAmount(e.amount!)} ${e.currency}',
            style: TextStyle(
              fontSize: 15,
              color: e.amount == null
                  ? Brand.muted
                  : e.category == 'Income'
                      ? Brand.greenText
                      : Brand.ink,
              fontWeight: FontWeight.w600,
            ),
          ),
        ),
      ),
    );
  }
}

class _Empty extends StatelessWidget {
  const _Empty(this.title, this.hint);

  final String title;
  final String hint;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(Icons.receipt_long, size: 48, color: Brand.muted),
            const SizedBox(height: 12),
            Text(
              title,
              style: Brand.section,
            ),
            Text(hint, style: const TextStyle(color: Brand.muted)),
          ],
        ),
      ),
    );
  }
}

bool _sameDay(DateTime a, DateTime b) =>
    a.year == b.year && a.month == b.month && a.day == b.day;

const monthNames = [
  'January',
  'February',
  'March',
  'April',
  'May',
  'June',
  'July',
  'August',
  'September',
  'October',
  'November',
  'December',
];

/// "Today", "Yesterday" or "18 December 2026".
String dayName(DateTime date, [DateTime? now]) {
  now ??= DateTime.now();
  if (_sameDay(date, now)) return 'Today';
  if (_sameDay(date, now.subtract(const Duration(days: 1)))) return 'Yesterday';
  return '${date.day} ${monthNames[date.month - 1]} ${date.year}';
}

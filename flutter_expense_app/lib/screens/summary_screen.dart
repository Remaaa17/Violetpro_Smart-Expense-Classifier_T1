import 'package:flutter/material.dart';

import '../app_theme.dart';
import '../budget.dart';
import '../expense_store.dart';
import '../money.dart';
import '../spending_chart.dart';
import '../widgets.dart';
import 'history_screen.dart';

/// Spending of one month: the total, the budget and each category.
class SummaryScreen extends StatefulWidget {
  const SummaryScreen({
    super.key,
    required this.store,
    required this.categories,
  });

  final ExpenseStore store;
  final List<String> categories;

  @override
  State<SummaryScreen> createState() => _SummaryScreenState();
}

class _SummaryScreenState extends State<SummaryScreen> {
  DateTime _month = DateTime(DateTime.now().year, DateTime.now().month);

  void _move(int months) =>
      setState(() => _month = DateTime(_month.year, _month.month + months));

  Future<void> _askBudget() async {
    final value = await showDialog<String>(
      context: context,
      builder: (_) => _BudgetDialog(widget.store.budget),
    );
    if (value != null) widget.store.setBudget(readAmount(value));
  }

  Future<void> _askCategoryBudget(String category) async {
    final value = await showDialog<String>(
      context: context,
      builder: (_) => _BudgetDialog(
        widget.store.categoryBudgets[category],
        title: '$category budget',
      ),
    );
    if (value != null) {
      widget.store.setCategoryBudget(category, readAmount(value));
    }
  }

  void _chooseCategory() {
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      builder: (sheet) => SafeArea(
        child: ListView(
          shrinkWrap: true,
          padding: const EdgeInsets.all(18),
          children: [
            const Text(
              'Budget per category',
              style: Brand.section,
            ),
            const Text(
              'For each month. Tap a category to set or change it.',
              style: TextStyle(color: Brand.muted),
            ),
            const SizedBox(height: 8),
            for (final c in widget.categories)
              if (c != 'Income')
                ListTile(
                  leading: CircleAvatar(
                    backgroundColor: Brand.categoryColor(c),
                    child: Icon(Brand.categoryIcon(c), color: Brand.navy),
                  ),
                  title: Text(c),
                  trailing: Text(
                    widget.store.categoryBudgets[c] == null
                        ? 'No budget'
                        : '${formatAmount(widget.store.categoryBudgets[c]!)} '
                            '${ExpenseStore.spending}',
                    style: const TextStyle(color: Brand.goldText),
                  ),
                  onTap: () {
                    Navigator.pop(sheet);
                    _askCategoryBudget(c);
                  },
                ),
          ],
        ),
      ),
    );
  }

  static final _round = IconButton.styleFrom(
    fixedSize: const Size(48, 48),
    side: const BorderSide(color: Brand.edge, width: 1.5),
  );

  @override
  Widget build(BuildContext context) {
    final store = widget.store;
    final now = DateTime.now();
    final isThisMonth = _month.year == now.year && _month.month == now.month;
    final month = store.inMonth(_month);
    final spent = store.spent(_month).entries.toList()
      ..sort((a, b) => b.value.compareTo(a.value));
    final total = spent.fold<double>(0, (sum, e) => sum + e.value);
    final noAmount = month.where((e) => e.amount == null).length;
    final otherMoney = month
        .where((e) => e.amount != null && e.currency != ExpenseStore.spending)
        .length;
    final budget = store.budget;
    // Forecasts are for the running month only.
    final statuses = {
      for (final b in isThisMonth ? store.budgets(now) : <BudgetStatus>[])
        b.name: b,
    };
    final warnings = [
      for (final b in statuses.values)
        if (b.state != BudgetState.onTrack) b,
    ];

    final spentText = FittedBox(
      fit: BoxFit.scaleDown,
      child: Text(
        '${formatAmount(total)} ${ExpenseStore.spending}',
        style: const TextStyle(
          fontSize: 34,
          letterSpacing: -0.8,
          fontWeight: FontWeight.w600,
          color: Colors.white,
        ),
      ),
    );

    return Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 600),
        child: ListView(
          padding: screenPadding(context),
          children: [
            Row(
              children: [
                Expanded(
                  child: Text(
                    '${monthNames[_month.month - 1]} ${_month.year}',
                    style: Brand.heading,
                  ),
                ),
                const SizedBox(width: 8),
                IconButton.outlined(
                  tooltip: 'Previous month',
                  style: _round,
                  onPressed: () => _move(-1),
                  icon: const Icon(Icons.chevron_left),
                ),
                const SizedBox(width: 8),
                IconButton.outlined(
                  tooltip: 'Next month',
                  style: _round,
                  onPressed: isThisMonth ? null : () => _move(1),
                  icon: const Icon(Icons.chevron_right),
                ),
              ],
            ),
            const SizedBox(height: 16),
            if (warnings.isNotEmpty) ...[
              Panel(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text(
                      'Budget warnings',
                      style: Brand.section,
                    ),
                    for (final b in warnings) BudgetNote(b),
                  ],
                ),
              ),
              const SizedBox(height: 14),
            ],
            Panel(
              color: Brand.navy,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'Spent',
                    style: TextStyle(color: Brand.onNavyMuted, fontSize: 16),
                  ),
                  if (budget == null)
                    spentText
                  else ...[
                    const SizedBox(height: 12),
                    RingPill(
                      value: total / budget,
                      label: 'Budget used',
                      color: total > budget ? Brand.onNavyRed : Brand.gold,
                      track: Brand.navyLight,
                      child: Column(
                        children: [
                          spentText,
                          Text(
                            'Budget ${formatAmount(budget)} '
                            '${ExpenseStore.spending}',
                            textAlign: TextAlign.center,
                            style: const TextStyle(color: Brand.onNavyMuted),
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(height: 4),
                    if (statuses[monthlyBudget] case final status?)
                      BudgetNote(status, onNavy: true)
                    else
                      Text(
                        total > budget
                            ? 'Over by ${formatAmount(total - budget)} '
                                '${ExpenseStore.spending}'
                            : '${formatAmount(budget - total)} '
                                '${ExpenseStore.spending} left',
                        style: const TextStyle(color: Colors.white),
                      ),
                  ],
                  const SizedBox(height: 14),
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      if (isThisMonth && total > 0)
                        _Fact(
                          Icons.trending_up,
                          '${formatAmount((total / now.day).roundToDouble())} '
                          '${ExpenseStore.spending} a day',
                        ),
                      if (isThisMonth)
                        _Fact(
                          Icons.event,
                          switch (daysLeftInMonth(now)) {
                            0 => 'Last day',
                            1 => '1 day left',
                            final days => '$days days left',
                          },
                        ),
                    ],
                  ),
                  const SizedBox(height: 10),
                  OutlinedButton.icon(
                    onPressed: _askBudget,
                    style: OutlinedButton.styleFrom(
                      foregroundColor: Colors.white,
                      side: const BorderSide(color: Colors.white, width: 1.5),
                    ),
                    icon: const Icon(Icons.savings_outlined),
                    label: Text(budget == null
                        ? 'Set a monthly budget'
                        : 'Change budget'),
                  ),
                ],
              ),
            ),
            if (total > 0) ...[
              const SizedBox(height: 14),
              Panel(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text('Your weeks', style: Brand.section),
                    const SizedBox(height: 14),
                    SpendingBlocks(
                      weeks: spentByWeek(store, _month),
                      month: _month,
                    ),
                  ],
                ),
              ),
            ],
            const SizedBox(height: 14),
            Panel(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'By category',
                    style: Brand.section,
                  ),
                  const SizedBox(height: 8),
                  if (spent.isEmpty)
                    const Text(
                      'No spending with an amount in this month.',
                      style: TextStyle(color: Brand.muted),
                    ),
                  for (final e in spent) ...[
                    if (store.categoryBudgets[e.key] case final limit?)
                      GrowingBar(
                        name: e.key,
                        value: (e.value / limit).clamp(0.0, 1.0),
                        label: '${formatAmount(e.value)} of '
                            '${formatAmount(limit)} ${ExpenseStore.spending}',
                        color: e.value > limit ? Brand.redText : Brand.navy,
                      )
                    else
                      GrowingBar(
                        name: e.key,
                        value: e.value / spent.first.value,
                        label:
                            '${formatAmount(e.value)} ${ExpenseStore.spending}',
                      ),
                    if (statuses[e.key] case final status?) BudgetNote(status),
                  ],
                  const SizedBox(height: 8),
                  OutlinedButton.icon(
                    onPressed: _chooseCategory,
                    icon: const Icon(Icons.tune),
                    label: const Text('Budget per category'),
                  ),
                  if (noAmount + otherMoney > 0) ...[
                    const SizedBox(height: 8),
                    Text(
                      [
                            if (noAmount > 0) '$noAmount without an amount',
                            if (otherMoney > 0)
                              '$otherMoney in other currencies',
                          ].join(' and ') +
                          ' not counted. Income is not counted as spending.',
                      style: const TextStyle(color: Brand.muted),
                    ),
                  ],
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

/// A small gold pill with one number, on a navy card.
class _Fact extends StatelessWidget {
  const _Fact(this.icon, this.text);

  final IconData icon;
  final String text;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 7),
      decoration: BoxDecoration(
        color: Brand.gold,
        borderRadius: BorderRadius.circular(99),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 18, color: Brand.navy),
          const SizedBox(width: 6),
          Flexible(
            child: Text(
              text,
              style: const TextStyle(fontWeight: FontWeight.w600),
            ),
          ),
        ],
      ),
    );
  }
}

/// Closes with the typed budget. Empty means no budget.
class _BudgetDialog extends StatefulWidget {
  const _BudgetDialog(this.budget, {this.title = 'Monthly budget'});

  final double? budget;
  final String title;

  @override
  State<_BudgetDialog> createState() => _BudgetDialogState();
}

class _BudgetDialogState extends State<_BudgetDialog> {
  final _form = GlobalKey<FormState>();
  late final _field =
      TextEditingController(text: amountForField(widget.budget));

  @override
  void dispose() {
    _field.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: Text(widget.title),
      content: Form(
        key: _form,
        child: TextFormField(
          controller: _field,
          autofocus: true,
          keyboardType: const TextInputType.numberWithOptions(decimal: true),
          decoration: const InputDecoration(
            suffixText: ExpenseStore.spending,
            hintText: 'Empty for no budget',
          ),
          validator: amountError,
        ),
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.pop(context),
          child: const Text('Cancel'),
        ),
        FilledButton(
          onPressed: () {
            if (_form.currentState!.validate()) {
              Navigator.pop(context, _field.text);
            }
          },
          child: const Text('Save budget'),
        ),
      ],
    );
  }
}

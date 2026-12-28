import 'dart:math';

import 'package:flutter/material.dart';

import 'app_theme.dart';
import 'expense_store.dart';
import 'money.dart';

/// Money spent in days 1-7, 8-14, 15-21, 22-28 and the rest of the month.
List<double> spentByWeek(ExpenseStore store, DateTime month) {
  final days = DateTime(month.year, month.month + 1, 0).day;
  final weeks = List<double>.filled((days / 7).ceil(), 0);
  for (final e in store.inMonth(month)) {
    if (e.amount == null ||
        e.currency != ExpenseStore.spending ||
        e.category == 'Income') {
      continue;
    }
    weeks[(e.date.day - 1) ~/ 7] += e.amount!;
  }
  return weeks;
}

/// The money one block stands for: 1, 2 or 5 and zeros, so that the highest
/// week has 5 blocks at most.
double blockAmount(double highest) {
  if (highest <= 0) return 1;
  final least = highest / 5;
  final power = pow(10, (log(least) / ln10).floor()).toDouble();
  for (final step in [1, 2, 5]) {
    if (step * power >= least * (1 - 1e-9)) return step * power;
  }
  return 10 * power;
}

int blocksFor(double amount, double block) =>
    amount <= 0 ? 0 : max(1, (amount / block).round());

/// Each week as a stack of blocks, with its exact amount on top.
class SpendingBlocks extends StatelessWidget {
  const SpendingBlocks({super.key, required this.weeks, required this.month});

  final List<double> weeks;
  final DateTime month;

  @override
  Widget build(BuildContext context) {
    final highest = weeks.reduce(max);
    final block = blockAmount(highest);
    final days = DateTime(month.year, month.month + 1, 0).day;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          crossAxisAlignment: CrossAxisAlignment.end,
          children: [
            for (final (i, amount) in weeks.indexed)
              Expanded(
                child: _Week(
                  days: _days(i * 7 + 1, min(i * 7 + 7, days)),
                  amount: amount,
                  blocks: blocksFor(amount, block),
                  highest: amount == highest,
                ),
              ),
          ],
        ),
        const SizedBox(height: 12),
        Text(
          'Days of the month. One block is about ${formatAmount(block)} '
          '${ExpenseStore.spending}. The star is the highest week.',
          style: const TextStyle(color: Brand.muted, fontSize: 13),
        ),
      ],
    );
  }

  static String _days(int first, int last) =>
      first == last ? '$first' : '$first–$last';
}

class _Week extends StatelessWidget {
  const _Week({
    required this.days,
    required this.amount,
    required this.blocks,
    required this.highest,
  });

  final String days;
  final double amount;
  final int blocks;
  final bool highest;

  @override
  Widget build(BuildContext context) {
    Widget line(String text, TextStyle style) => FittedBox(
          fit: BoxFit.scaleDown,
          child: Text(text, maxLines: 1, style: style),
        );
    return Semantics(
      label: 'Days $days: ${formatAmount(amount)} ${ExpenseStore.spending}',
      excludeSemantics: true,
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 2),
        child: Column(
          children: [
            line(
              formatAmount(amount),
              TextStyle(
                fontWeight: FontWeight.w600,
                color: amount > 0 ? Brand.ink : Brand.muted,
              ),
            ),
            const SizedBox(height: 4),
            if (blocks == 0)
              Container(
                height: 6,
                decoration: BoxDecoration(
                  color: Brand.track,
                  borderRadius: BorderRadius.circular(3),
                ),
              ),
            for (var i = 0; i < blocks; i++)
              Container(
                height: 34,
                margin: const EdgeInsets.only(top: 2),
                decoration: BoxDecoration(
                  color: highest ? Brand.gold : Brand.navySoft,
                  borderRadius: BorderRadius.circular(10),
                ),
                child: highest && i == 0
                    ? const Center(
                        child: Icon(Icons.star_rounded,
                            size: 20, color: Brand.navy),
                      )
                    : null,
              ),
            const SizedBox(height: 6),
            line(days, const TextStyle(color: Brand.muted, fontSize: 13)),
          ],
        ),
      ),
    );
  }
}

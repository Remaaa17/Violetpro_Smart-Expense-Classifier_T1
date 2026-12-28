import 'dart:convert';

import 'package:shared_preferences/shared_preferences.dart';

import 'budget.dart';

/// One saved expense.
class Expense {
  Expense({
    required this.id,
    required this.text,
    required this.category,
    required this.amount,
    required this.currency,
    required this.date,
  });

  factory Expense.fromJson(Map<String, dynamic> json) => Expense(
        id: json['id'],
        text: json['text'],
        category: json['category'],
        amount: (json['amount'] as num?)?.toDouble(),
        currency: json['currency'],
        date: DateTime.parse(json['date']),
      );

  final String id;
  String text;
  String category;

  /// Null when the sentence has no amount and the user typed none.
  double? amount;
  String currency;
  DateTime date;

  Map<String, dynamic> toJson() => {
        'id': id,
        'text': text,
        'category': category,
        'amount': amount,
        'currency': currency,
        'date': date.toIso8601String(),
      };
}

/// What happened to a saved file that could not be read.
enum StoreProblem { restored, empty }

/// The user's expenses, corrections and budget, kept on the phone only.
///
/// Everything is one JSON text, written with [save] after each change.
class ExpenseStore {
  ExpenseStore({String? saved, required this.save}) {
    if (saved != null) _read(saved);
  }

  /// Opens the file on this phone. Each change first copies the last good file
  /// to a backup. A file that cannot be read is kept, never overwritten.
  static Future<ExpenseStore> open(SharedPreferences prefs) async {
    final saved = prefs.getString('expenses');
    var good = saved;
    final store = ExpenseStore(save: (data) async {
      final before = good;
      good = data;
      if (before != null) await prefs.setString('expenses_backup', before);
      await prefs.setString('expenses', data);
    });
    if (saved == null || store._read(saved)) return store;

    good = null; // do not copy the broken file over the backup
    final now = DateTime.now().millisecondsSinceEpoch;
    await prefs.setString('expenses_broken_$now', saved);
    final backup = prefs.getString('expenses_backup');
    store.problem = backup != null && store._read(backup)
        ? StoreProblem.restored
        : StoreProblem.empty;
    store._changed();
    await store.written;
    return store;
  }

  /// False, and nothing changes, when the text is not a saved file.
  bool _read(String saved) {
    try {
      final data = json.decode(saved) as Map<String, dynamic>;
      final expenses = [for (final e in data['expenses']) Expense.fromJson(e)];
      final corrections = Map<String, String>.from(data['corrections']);
      final amount = (data['budget'] as num?)?.toDouble();
      final online = data['online'] as bool?;
      final perCategory = {
        for (final e in ((data['category_budgets'] ?? {}) as Map).entries)
          e.key as String: (e.value as num).toDouble(),
      };
      _expenses.addAll(expenses);
      categoryBudgets.addAll(perCategory);
      _corrections.addAll(corrections);
      budget = amount;
      onlineHelp = online;
      return true;
    } catch (_) {
      return false;
    }
  }

  /// Set when the saved file could not be read.
  StoreProblem? problem;

  /// Ends when every change so far is on the phone.
  Future<void> written = Future.value();

  static const spending = 'EGP'; // totals and the budget are in Egyptian pounds

  final Future<void> Function(String) save;

  /// Called after every change, so the screens show it.
  void Function()? onChange;

  final List<Expense> _expenses = []; // newest first
  final Map<String, String> _corrections = {}; // sentence key -> category
  double? budget;

  /// Budgets per category for each month, in [spending].
  final Map<String, double> categoryBudgets = {};

  /// May unclear sentences go to the server? Null: the user was not asked yet.
  bool? onlineHelp;
  int _nextId = 0;

  List<Expense> get expenses => List.unmodifiable(_expenses);

  /// The same sentence with other numbers or punctuation gives the same key.
  static String key(String text) => text
      .toLowerCase()
      .replaceAll(RegExp(r'[\p{N}\p{P}\p{S}]+', unicode: true), ' ')
      .trim()
      .split(RegExp(r'\s+'))
      .join(' ');

  /// The category the user chose before for this sentence.
  String? correctionFor(String text) => _corrections[key(text)];

  Expense add({
    required String text,
    required String category,
    required String modelCategory,
    required double? amount,
    required String currency,
    DateTime? date,
  }) {
    final now = date ?? DateTime.now();
    final expense = Expense(
      id: '${DateTime.now().microsecondsSinceEpoch}-${_nextId++}',
      text: text,
      category: category,
      amount: amount,
      currency: currency,
      date: now,
    );
    _expenses.insert(0, expense);
    if (category != modelCategory) _remember(text, category);
    _changed();
    return expense;
  }

  void update(
    Expense expense, {
    required String text,
    required String category,
    required double? amount,
    required String currency,
    required DateTime date,
  }) {
    if (category != expense.category) _remember(text, category);
    if (date != expense.date) {
      _expenses.remove(expense);
      final at = _expenses.indexWhere((e) => !e.date.isAfter(date));
      _expenses.insert(at < 0 ? _expenses.length : at, expense);
    }
    expense
      ..text = text
      ..category = category
      ..amount = amount
      ..currency = currency
      ..date = date;
    _changed();
  }

  /// Returns where it was, so it can be put back.
  int delete(Expense expense) {
    final at = _expenses.indexOf(expense);
    _expenses.removeAt(at);
    _changed();
    return at;
  }

  void restore(Expense expense, int at) {
    _expenses.insert(at.clamp(0, _expenses.length), expense);
    _changed();
  }

  void setBudget(double? value) {
    budget = value == null || value <= 0 ? null : value;
    _changed();
  }

  void setCategoryBudget(String category, double? value) {
    value == null || value <= 0
        ? categoryBudgets.remove(category)
        : categoryBudgets[category] = value;
    _changed();
  }

  /// The monthly budget first, then each category budget, for this month.
  List<BudgetStatus> budgets(DateTime today) {
    final spentNow = spent(today);
    final total = spentNow.values.fold<double>(0, (sum, v) => sum + v);
    return [
      if (budget != null) budgetStatus(monthlyBudget, budget!, total, today),
      for (final e in categoryBudgets.entries)
        budgetStatus(e.key, e.value, spentNow[e.key] ?? 0, today),
    ];
  }

  /// Money received this month, in [spending].
  double income(DateTime month) => inMonth(month)
      .where((e) =>
          e.category == 'Income' && e.amount != null && e.currency == spending)
      .fold(0, (sum, e) => sum + e.amount!);

  void setOnlineHelp(bool value) {
    onlineHelp = value;
    _changed();
  }

  List<Expense> inMonth(DateTime month) => [
        for (final e in _expenses)
          if (e.date.year == month.year && e.date.month == month.month) e,
      ];

  /// Money spent per category in a month, in [spending]. Income is not spending.
  Map<String, double> spent(DateTime month) {
    final totals = <String, double>{};
    for (final e in inMonth(month)) {
      if (e.amount == null ||
          e.currency != spending ||
          e.category == 'Income') {
        continue;
      }
      totals[e.category] = (totals[e.category] ?? 0) + e.amount!;
    }
    return totals;
  }

  void _remember(String text, String category) {
    final k = key(text);
    if (k.isNotEmpty) _corrections[k] = category;
  }

  void _changed() {
    final data = json.encode({
      'expenses': [for (final e in _expenses) e.toJson()],
      'corrections': _corrections,
      'budget': budget,
      'online': onlineHelp,
      'category_budgets': categoryBudgets,
    });
    // One at a time, in order. A failed save does not stop the next one.
    written = written.then((_) => save(data), onError: (_) => save(data));
    onChange?.call();
  }
}

/// Reads the amount and its currency from an expense, such as "دفعت 200 جنيه" or "paid $5".
library;

/// The currencies the app knows. A sentence with none is in Egyptian pounds.
const currencies = ['EGP', 'USD', 'EUR', 'SAR', 'AED'];

class Money {
  const Money(this.amount, this.currency);

  final double amount;
  final String currency;

  @override
  bool operator ==(Object other) =>
      other is Money && other.amount == amount && other.currency == currency;

  @override
  int get hashCode => Object.hash(amount, currency);

  @override
  String toString() => '${formatAmount(amount)} $currency';
}

const _currencyWords = {
  'EGP': [
    'جنيه',
    'جنيهات',
    'جنية',
    'جنيها',
    'ج.م',
    'جم',
    'egp',
    'le',
    'pound',
    'pounds'
  ],
  'USD': [r'$', 'دولار', 'دولارات', 'usd', 'dollar', 'dollars'],
  'EUR': ['€', 'يورو', 'eur', 'euro', 'euros'],
  'SAR': ['ريال', 'sar', 'riyal', 'riyals'],
  'AED': ['درهم', 'دراهم', 'aed', 'dirham', 'dirhams'],
};

/// Numbers people write as words in Egyptian Arabic.
const _numberWords = {
  'مية': 100,
  'ميه': 100,
  'مائة': 100,
  'مايه': 100,
  'ميتين': 200,
  'مئتين': 200,
  'تلتمية': 300,
  'ربعمية': 400,
  'خمسمية': 500,
  'الف': 1000,
  'ألف': 1000,
  'الفين': 2000,
  'ألفين': 2000,
};

const _thousands = {'الف', 'ألف', 'آلاف', 'الاف', 'k'};

final _number = RegExp(r'(\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?');
final _letter = RegExp(r'[\p{L}\p{N}]', unicode: true);

/// The amount nearest to a currency word, or the first number. Null without a number.
Money? findAmount(String text) {
  text = _westernDigits(text).toLowerCase();
  final numbers = <(double, int, int)>[]; // value, start, end
  for (final m in _number.allMatches(text)) {
    var value = double.parse(m[0]!.replaceAll(',', ''));
    var end = m.end;
    final next = _wordAfter(text, end);
    if (next != null && _thousands.contains(next.$1)) {
      value *= 1000;
      end = next.$2;
    }
    numbers.add((value, m.start, end));
  }
  for (final entry in _numberWords.entries) {
    for (final at in _wordsAt(text, entry.key)) {
      if (!numbers.any((n) => at >= n.$1 && at < n.$3)) {
        numbers.add((entry.value.toDouble(), at, at + entry.key.length));
      }
    }
  }
  if (numbers.isEmpty) return null;
  numbers.sort((a, b) => a.$2.compareTo(b.$2));

  final named = <(String, int)>[]; // currency, position
  for (final entry in _currencyWords.entries) {
    for (final word in entry.value) {
      for (final at in _wordsAt(text, word)) {
        named.add((entry.key, at));
      }
    }
  }
  if (named.isEmpty) return Money(numbers.first.$1, 'EGP');

  var best = (numbers.first, named.first, 1 << 30);
  for (final n in numbers) {
    for (final c in named) {
      final gap = c.$2 >= n.$3 ? c.$2 - n.$3 : n.$2 - c.$2;
      if (gap < best.$3) best = (n, c, gap);
    }
  }
  return Money(best.$1.$1, best.$2.$1);
}

/// "1,250" or "12.5", without ".0".
String formatAmount(double value) {
  final whole = value == value.roundToDouble();
  final parts = value.toStringAsFixed(whole ? 0 : 2).split('.');
  final digits = parts[0].replaceAllMapped(
    RegExp(r'(\d)(?=(\d{3})+$)'),
    (m) => '${m[1]},',
  );
  return parts.length > 1 ? '$digits.${parts[1]}' : digits;
}

final _typedAmount = RegExp(r'^(\d{1,3}(,\d{3})+|\d+)(\.\d+)?$');

/// The amount the user typed. Null when it is empty or not an amount above 0.
double? readAmount(String text) {
  text = _westernDigits(text).trim();
  if (!_typedAmount.hasMatch(text)) return null;
  final value = double.parse(text.replaceAll(',', ''));
  return value > 0 ? value : null;
}

/// What is wrong with a typed amount, or null. Empty is allowed.
String? amountError(String? text) =>
    text == null || text.trim().isEmpty || readAmount(text) != null
        ? null
        : 'Enter a number above 0, such as 150 or 12.50.';

/// An amount as the user would type it.
String amountForField(double? value) =>
    value == null ? '' : formatAmount(value).replaceAll(',', '');

String _westernDigits(String text) {
  final out = StringBuffer();
  for (final rune in text.runes) {
    if (rune >= 0x660 && rune <= 0x669) {
      out.writeCharCode(0x30 + rune - 0x660); // Arabic digits
    } else if (rune >= 0x6F0 && rune <= 0x6F9) {
      out.writeCharCode(0x30 + rune - 0x6F0); // Persian digits
    } else if (rune == 0x66B) {
      out.write('.');
    } else if (rune == 0x66C) {
      out.write(',');
    } else {
      out.writeCharCode(rune);
    }
  }
  return out.toString();
}

/// Where `word` stands as a whole word. A symbol such as $ needs no spaces around it.
Iterable<int> _wordsAt(String text, String word) sync* {
  final symbol = !_letter.hasMatch(word);
  for (var at = text.indexOf(word); at >= 0; at = text.indexOf(word, at + 1)) {
    final before = at == 0 ? '' : text[at - 1];
    final after = at + word.length >= text.length ? '' : text[at + word.length];
    // An Arabic letter such as ب ("for") can stick to the front of a word.
    final joined = before == 'ب' && (at < 2 || !_letter.hasMatch(text[at - 2]));
    if (symbol ||
        ((before.isEmpty || !_letter.hasMatch(before) || joined) &&
            (after.isEmpty || !_letter.hasMatch(after)))) {
      yield at;
    }
  }
}

/// The word that starts after `at` (spaces skipped), and where it ends.
(String, int)? _wordAfter(String text, int at) {
  final m =
      RegExp(r'^\s*([\p{L}]+)', unicode: true).firstMatch(text.substring(at));
  return m == null ? null : (m[1]!, at + m.end);
}

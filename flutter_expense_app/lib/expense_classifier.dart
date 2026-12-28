import 'dart:convert';
import 'dart:math';

/// What the LLM did, with the same names as in the API. [offline] is only in the app.
enum Help {
  offline,
  notNeeded,
  confirmed,
  corrected,
  unclear,
  unavailable,
  disabled,

  /// The user chose this category for the same sentence before. Only in the app.
  user,
}

/// The answer for one expense.
class Prediction {
  const Prediction({
    required this.text,
    required this.correctedText,
    required this.corrections,
    required this.category,
    required this.message,
    required this.confidence,
    required this.language,
    required this.top3,
    required this.keyWords,
    required this.milliseconds,
    this.modelCategory = '',
    this.help = Help.notNeeded,
    this.spelledByLlm = false,
    this.onServer = false,
  });

  /// Below this the model is often wrong, so the app asks the user to check.
  static const sure = 0.70;

  /// What the user wrote for this expense, and the same text after spelling.
  final String text;
  final String correctedText;

  /// Such as "payed → paid".
  final List<String> corrections;

  /// Null when the text does not say what the money was for.
  final String? category;

  /// Asks for more details when there is no category.
  final String? message;

  final double confidence;
  final String language;
  final List<MapEntry<String, double>> top3;
  final List<String> keyWords;

  /// Time to find the category, on the phone or on the server.
  final double milliseconds;

  /// What our own model chose, before any help.
  final String modelCategory;
  final Help help;
  final bool spelledByLlm;

  /// The API gave this answer, not the phone.
  final bool onServer;

  bool get isSure => category != null && confidence >= sure;

  /// The same answer with the category the user chose before.
  Prediction chosenByUser(String userCategory) => Prediction(
        text: text,
        correctedText: correctedText,
        corrections: corrections,
        category: userCategory,
        message: message,
        confidence: confidence,
        language: language,
        top3: top3,
        keyWords: keyWords,
        milliseconds: milliseconds,
        modelCategory: modelCategory,
        help: Help.user,
        spelledByLlm: spelledByLlm,
        onServer: onServer,
      );

  Prediction withText(
    String text,
    String correctedText,
    List<String> corrections,
  ) =>
      Prediction(
        text: text,
        correctedText: correctedText,
        corrections: corrections,
        category: category,
        message: message,
        confidence: confidence,
        language: language,
        top3: top3,
        keyWords: keyWords,
        milliseconds: milliseconds,
        modelCategory: modelCategory,
        help: help,
      );
}

/// Runs the exported scikit-learn model (TF-IDF + Logistic Regression) on the phone.
///
/// The steps copy src/spelling.py, src/text.py and src/pipeline.py, without the LLMs.
/// The model and the word lists come from scripts/export_mobile_model.py, and the
/// test compares the answers with Python.
class ExpenseClassifier {
  ExpenseClassifier(String modelJson) : _model = json.decode(modelJson) {
    _words = _Features(_model['words'], 0);
    _chars = _Features(_model['chars'], _words.length);
    _expenseWords = Set.from(_model['expense_words']);
    _realWords = Set.from(_model['real_words']);
    _vagueWords = Set.from(_model['vague_words']);
    _separator = RegExp(
      _model['separator'],
      unicode: true,
      caseSensitive: false,
    );
    _arabicAnd = RegExp(_model['arabic_and'], unicode: true);
  }

  final Map<String, dynamic> _model;
  late final _Features _words;
  late final _Features _chars;
  late final Set<String> _expenseWords;
  late final Set<String> _realWords;
  late final Set<String> _vagueWords;
  late final RegExp _separator;
  late final RegExp _arabicAnd;

  static final _wordPattern = RegExp(r'[\p{L}\p{N}_]+', unicode: true);

  List<String> get categories => List<String>.from(_model['categories']);

  /// Every expense in a sentence: "coffee and uber and electricity bill" gives three.
  ///
  /// A part is an expense of its own only if the model is sure about it and its
  /// category differs from the one before it. Anything else stays with its neighbour.
  List<Prediction> predictAll(String text) {
    text = _clean(text);
    final parts = _split(text);
    if (parts.length > 1) {
      final found = <Prediction>[];
      var start = 0, end = 0;
      for (final part in parts) {
        final answer = predict(part);
        final at = text.indexOf(part, end);
        end = at + part.length;
        if (answer.isSure &&
            (found.isEmpty || answer.category != found.last.category)) {
          start = found.isEmpty ? 0 : at;
          found.add(answer);
        }
        if (found.isNotEmpty && text.substring(start, end) != found.last.text) {
          final whole = text.substring(start, end);
          final (corrected, changes) = _correctSpelling(whole);
          found.last = found.last.withText(whole, corrected, changes);
        }
      }
      if (found.length > 1) return found;
    }
    return [predict(text)];
  }

  List<String> _split(String text) {
    final parts = [
      for (final piece in text.split(_separator))
        for (final part in piece.split(_arabicAnd))
          part.replaceAll(RegExp(r'^[ .]+|[ .]+$'), ''),
    ].where((part) => part.length > 2).toList();
    return parts.isEmpty ? [text.trim()] : parts;
  }

  Prediction predict(String text) {
    final watch = Stopwatch()..start();
    text = _clean(text);
    final (corrected, corrections) = _correctSpelling(text);
    final clean = _normalize(corrected);
    final words = _wordPattern
        .allMatches(clean)
        .map((m) => m[0]!)
        .where((w) => w.length > 1)
        .toList();
    final wordFeatures = _words.weigh(words);
    final features = {...wordFeatures, ..._chars.weigh(_pieces(clean))};

    final names = categories;
    final scale = _model['scale'] as double;
    final scores = List.generate(names.length, (c) {
      final weights = _model['weights'][c] as List;
      var score = (_model['intercept'][c] as num).toDouble();
      features.forEach((i, value) => score += value * weights[i] * scale);
      return score;
    });
    final highest = scores.reduce(max);
    final exps = scores.map((s) => exp(s - highest)).toList();
    final total = exps.reduce((a, b) => a + b);
    final ranked = List.generate(names.length, (c) => c)
      ..sort((a, b) => exps[b].compareTo(exps[a]));

    // The words that pushed the model towards its answer
    final best = _model['weights'][ranked.first] as List;
    final helpful = wordFeatures.entries.where((f) => best[f.key] > 0).toList()
      ..sort(
        (a, b) => (b.value * best[b.key]).compareTo(a.value * best[a.key]),
      );

    // "paid 200" and "asdfgh" do not say what the money was for
    final confidence = exps[ranked.first] / total;
    final telling = RegExp(r'\p{L}+', unicode: true)
        .allMatches(clean)
        .map((m) => m[0]!)
        .where((w) => !_vagueWords.contains(w));
    final isClear = telling.isNotEmpty &&
        (confidence >= Prediction.sure || telling.any(_words.knows));
    final language = detectLanguage(corrected);
    final arabic = language == 'Arabic' || language == 'Mixed';
    final isSure = isClear && confidence >= Prediction.sure;

    return Prediction(
      text: text,
      correctedText: corrected,
      corrections: corrections,
      category: isClear ? names[ranked.first] : null,
      message: isClear
          ? null
          : _model['ask_for_details'][arabic ? 'arabic' : 'english'],
      confidence: confidence,
      language: language,
      modelCategory: names[ranked.first],
      help: isSure ? Help.notNeeded : Help.offline,
      milliseconds: watch.elapsedMicroseconds / 1000,
      top3: [
        for (final c in ranked.take(3)) MapEntry(names[c], exps[c] / total),
      ],
      keyWords: [
        for (final f in helpful.take(3))
          if (_words.terms[f.key] != 'num') _words.terms[f.key],
      ],
    );
  }

  static String detectLanguage(String text) {
    final arabic = RegExp(r'[؀-ۿ]').allMatches(text).length;
    final english = RegExp(r'[a-zA-Z]').allMatches(text).length;
    if (arabic + english == 0) return 'Unknown';
    final ratio = arabic / (arabic + english);
    if (ratio > 0.8) return 'Arabic';
    if (ratio < 0.2) return 'English';
    return 'Mixed';
  }

  /// The corrected text and the changes.
  (String, List<String>) _correctSpelling(String text) {
    final changes = <String>[];
    final corrected = text.replaceAllMapped(_wordPattern, (m) {
      final word = m[0]!;
      final lower = word.toLowerCase();
      final right =
          _model['corrections'][lower] as String? ?? _closestWord(lower);
      if (right == null) return word;
      changes.add('$word → $right');
      return right;
    });
    return (corrected, changes);
  }

  static final _englishWord = RegExp(r'^[a-z]{5,}$');

  /// The expense word this English typo stands for, or null if nothing is close.
  String? _closestWord(String word) {
    if (!_englishWord.hasMatch(word) ||
        _expenseWords.contains(word) ||
        _realWords.contains(word)) {
      return null;
    }
    var best = word.length < 8 ? 1 : 2; // letters that may be wrong
    String? closest;
    for (final right in _expenseWords) {
      if (right[0] != word[0] || (right.length - word.length).abs() > best) {
        continue;
      }
      final distance = _distance(word, right);
      if (distance < best ||
          distance == best &&
              (closest == null || right.compareTo(closest) < 0)) {
        best = distance;
        closest = right;
      }
    }
    return closest;
  }

  /// Letters to add, remove, change or swap to turn a into b.
  static int _distance(String a, String b) {
    var before = <int>[];
    var row = List.generate(b.length + 1, (j) => j);
    for (var i = 1; i <= a.length; i++) {
      final last = before;
      before = row;
      row = [i];
      for (var j = 1; j <= b.length; j++) {
        final same = a[i - 1] == b[j - 1];
        var cost = min(before[j], row[j - 1]) + 1;
        cost = min(cost, before[j - 1] + (same ? 0 : 1));
        if (i > 1 && j > 1 && a[i - 1] == b[j - 2] && a[i - 2] == b[j - 1]) {
          cost = min(cost, last[j - 2] + 1);
        }
        row.add(cost);
      }
    }
    return row.last;
  }

  static String _clean(String text) => text
      .trim()
      .replaceAll(RegExp(r'\s+'), ' ')
      .replaceAll(RegExp(r'[!?]{2,}'), '!');

  static String _normalize(String text) => text
      .toLowerCase()
      .replaceAll(RegExp(r'http\S+|www\S+'), '')
      .replaceAll(RegExp(r'[إأآ]'), 'ا')
      .replaceAll(RegExp(r'[ؤئ]'), 'ء')
      .replaceAll(RegExp(r'[ً-ٟ]'), '')
      .replaceAll('ة', 'ه')
      .replaceAll(RegExp(r'\p{Nd}+', unicode: true), ' num ')
      .trim()
      .replaceAll(RegExp(r'\s+'), ' ');

  /// Pieces of 2 to 4 letters inside each word ("char_wb" in scikit-learn).
  List<String> _pieces(String text) {
    final pieces = <String>[];
    for (final word in text.split(' ').where((w) => w.isNotEmpty)) {
      final padded = ' $word ';
      for (var n = _model['chars']['min'] as int;
          n <= _model['chars']['max'];
          n++) {
        if (padded.length <= n) {
          pieces.add(padded); // shorter than the piece: count it once
          break;
        }
        for (var i = 0; i + n <= padded.length; i++) {
          pieces.add(padded.substring(i, i + n));
        }
      }
    }
    return pieces;
  }
}

/// One TF-IDF vocabulary.
class _Features {
  _Features(Map<String, dynamic> data, this._offset)
      : terms = List<String>.from(data['terms']),
        _idf = List<num>.from(data['idf']) {
    for (var i = 0; i < terms.length; i++) {
      _index[terms[i]] = i;
    }
  }

  final List<String> terms;
  final List<num> _idf;
  final int _offset;
  final _index = <String, int>{};

  int get length => terms.length;

  bool knows(String word) => _index.containsKey(word);

  /// Feature number -> TF-IDF value, scaled to length 1.
  Map<int, double> weigh(List<String> found) {
    final counts = <int, int>{};
    for (final term in found) {
      final i = _index[term];
      if (i != null) counts[i] = (counts[i] ?? 0) + 1;
    }
    final values = counts.map((i, n) => MapEntry(i, (1 + log(n)) * _idf[i]));
    final length = sqrt(values.values.fold(0.0, (sum, v) => sum + v * v));
    return values.map((i, v) => MapEntry(i + _offset, v / length));
  }
}

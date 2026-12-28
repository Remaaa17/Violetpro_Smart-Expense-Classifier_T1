import 'dart:async';
import 'dart:convert';

import 'package:http/http.dart' as http;

import 'expense_classifier.dart';

/// Asks for a better answer. Null means: no answer, keep the one from the phone.
typedef AskOnline = Future<List<Prediction>?> Function(
  String text, {
  required bool voice,
});

/// The project's API. For another server:
/// flutter run --dart-define=API=http://192.168.1.5:8000
const _api = String.fromEnvironment(
  'API',
  defaultValue: 'https://reemaieng-smart-expense-classifie-ai-intern.hf.space',
);

/// The API has the two LLMs. Their secret key stays there, never in the app.
Future<List<Prediction>?> askApi(String text, {required bool voice}) async {
  try {
    final response = await http
        .post(
          Uri.parse('$_api/api/v1/predict/multi'),
          headers: {'Content-Type': 'application/json'},
          body: json.encode({'text': text, 'use_llm': true, 'voice': voice}),
        )
        .timeout(const Duration(seconds: 15));
    if (response.statusCode != 200) return null;
    return readAnswer(utf8.decode(response.bodyBytes));
  } catch (_) {
    return null; // no internet, or the server sleeps: the phone has an answer
  }
}

List<Prediction> readAnswer(String body) => [
      for (final e in json.decode(body)['expenses'] as List) _read(e),
    ];

Prediction _read(Map<String, dynamic> e) {
  final text = e['original_text'] as String;
  final corrected = e['corrected_text'] as String;
  final changes = List<String>.from(e['corrections_made']);
  return Prediction(
    onServer: true,
    text: text,
    correctedText: corrected,
    // The second LLM can change the sentence without a list of words
    corrections: changes.isEmpty && corrected != text ? [corrected] : changes,
    spelledByLlm:
        e['spelling_source'] == 'llm' || changes.isEmpty && corrected != text,
    category: e['category'],
    message: e['message'],
    confidence: (e['confidence'] as num).toDouble(),
    modelCategory: e['model_category'],
    language: switch (e['language']) {
      'arabic' => 'Arabic',
      'english' => 'English',
      'code-switched' => 'Mixed',
      _ => 'Unknown',
    },
    help: switch (e['llm_status']) {
      'not_needed' => Help.notNeeded,
      'confirmed' => Help.confirmed,
      'corrected' => Help.corrected,
      'unclear' => Help.unclear,
      'unavailable' => Help.unavailable,
      _ => Help.disabled,
    },
    top3: [
      for (final c in e['top_3_predictions'])
        MapEntry(c['category'], (c['confidence'] as num).toDouble()),
    ],
    keyWords: const [],
    milliseconds: (e['processing_time_ms'] as num).toDouble(),
  );
}

/// Explains a money question in plain words. Null: no answer from the server.
typedef AskAdvice = Future<String?> Function(
  String question,
  Map<String, dynamic> facts,
);

/// Sends the question and this month's totals, never the expense texts.
Future<String?> askAdviceApi(
  String question,
  Map<String, dynamic> facts,
) async {
  try {
    final response = await http
        .post(
          Uri.parse('$_api/api/v1/ask'),
          headers: {'Content-Type': 'application/json'},
          body: json.encode({'question': question, 'facts': facts}),
        )
        .timeout(const Duration(seconds: 20));
    if (response.statusCode != 200) return null;
    return json.decode(utf8.decode(response.bodyBytes))['answer'] as String?;
  } catch (_) {
    return null; // the numbers from the phone are still shown
  }
}

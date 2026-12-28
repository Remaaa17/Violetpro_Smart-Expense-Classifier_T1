import 'dart:convert';
import 'dart:math';
import 'package:flutter/services.dart';

class ExpenseClassifier {
  Map<String, dynamic>? tfidfParamsEnglish;
  Map<String, dynamic>? classifierParamsEnglish;
  Map<String, dynamic>? tfidfParamsArabic;
  Map<String, dynamic>? classifierParamsArabic;
  Map<String, dynamic>? metadata;
  bool isLoaded = false;

  // Load both models
  Future<void> loadModel() async {
    try {
      print('Loading models...');
      
      // Load English TF-IDF vectorizer
      final tfidfJsonEn = await rootBundle.loadString('assets/tfidf_vectorizer.json');
      tfidfParamsEnglish = json.decode(tfidfJsonEn);
      
      // Load English classifier
      final classifierJsonEn = await rootBundle.loadString('assets/classifier.json');
      classifierParamsEnglish = json.decode(classifierJsonEn);
      
      // Load Arabic TF-IDF vectorizer
      final tfidfJsonAr = await rootBundle.loadString('assets/tfidf_vectorizer_arabic.json');
      tfidfParamsArabic = json.decode(tfidfJsonAr);
      
      // Load Arabic classifier
      final classifierJsonAr = await rootBundle.loadString('assets/classifier_arabic.json');
      classifierParamsArabic = json.decode(classifierJsonAr);
      
      // Load metadata
      final metadataJson = await rootBundle.loadString('assets/model_metadata.json');
      metadata = json.decode(metadataJson);
      
      isLoaded = true;
      print('Models loaded successfully!');
      print('English Categories: ${classifierParamsEnglish!['classes'].length}');
      print('Arabic Categories: ${classifierParamsArabic!['classes'].length}');
    } catch (e) {
      print('Error loading model: $e');
      isLoaded = false;
      rethrow;
    }
  }

  // Detect if text is Arabic
  bool isArabicText(String text) {
    // Check for Arabic Unicode range
    final arabicRegex = RegExp(r'[\u0600-\u06FF]');
    final arabicMatches = arabicRegex.allMatches(text).length;
    final totalChars = text.replaceAll(RegExp(r'\s'), '').length;
    
    // If more than 30% Arabic characters, consider it Arabic
    return totalChars > 0 && (arabicMatches / totalChars) > 0.3;
  }

  // Preprocess text
  String preprocessText(String text, {required bool isArabic}) {
    // Lowercase
    text = text.toLowerCase();
    
    if (isArabic) {
      // Keep Arabic characters and spaces
      text = text.replaceAll(RegExp(r'[^\u0600-\u06FF\s]'), ' ');
      // Normalize Arabic characters
      text = text.replaceAll(RegExp(r'[\u064B-\u065F]'), ''); // Remove diacritics
      text = text.replaceAll(RegExp(r'[أإآ]'), 'ا');
      text = text.replaceAll('ة', 'ه');
      text = text.replaceAll('ى', 'ي');
    } else {
      // Keep only English letters and spaces
      text = text.replaceAll(RegExp(r'[^a-z\s]'), ' ');
    }
    
    // Remove extra spaces
    text = text.trim().replaceAll(RegExp(r'\s+'), ' ');
    
    return text;
  }

  // Apply TF-IDF vectorization
  List<double> applyTfidf(String text, Map<String, dynamic> tfidfParams) {
    final vocabulary = Map<String, int>.from(tfidfParams['vocabulary']);
    final idf = List<double>.from(tfidfParams['idf']);
    final vocabSize = vocabulary.length;

    // Split text into words
    List<String> words = text.split(' ').where((w) => w.isNotEmpty).toList();

    // Count term frequencies
    Map<String, int> termCounts = {};
    for (var word in words) {
      termCounts[word] = (termCounts[word] ?? 0) + 1;
    }

    // Create feature vector
    List<double> features = List.filled(vocabSize, 0.0);

    for (var entry in termCounts.entries) {
      String word = entry.key;
      int count = entry.value;

      if (vocabulary.containsKey(word)) {
        int idx = vocabulary[word]!;
        // TF-IDF = TF * IDF
        double tf = count / words.length;
        features[idx] = tf * idf[idx];
      }
    }

    // Normalize (L2 norm)
    double norm = 0.0;
    for (var val in features) {
      norm += val * val;
    }
    norm = sqrt(norm);

    if (norm > 0) {
      for (int i = 0; i < features.length; i++) {
        features[i] /= norm;
      }
    }

    return features;
  }

  // Predict category
  Map<String, dynamic> predict(String text) {
    if (!isLoaded) {
      throw Exception('Model not loaded. Call loadModel() first.');
    }

    // Auto-detect language
    bool isArabic = isArabicText(text);
    
    // Select appropriate model
    Map<String, dynamic> tfidfParams = isArabic ? tfidfParamsArabic! : tfidfParamsEnglish!;
    Map<String, dynamic> classifierParams = isArabic ? classifierParamsArabic! : classifierParamsEnglish!;

    // Preprocess
    String processedText = preprocessText(text, isArabic: isArabic);

    // Apply TF-IDF
    List<double> features = applyTfidf(processedText, tfidfParams);

    // Get classifier parameters
    List<dynamic> classes = classifierParams['classes'];
    List<dynamic> coef = classifierParams['coef'];
    List<dynamic> intercept = classifierParams['intercept'];

    // Calculate scores for each class
    List<double> scores = [];
    for (int i = 0; i < classes.length; i++) {
      double score = intercept[i].toDouble();
      List<dynamic> weights = coef[i];
      
      for (int j = 0; j < features.length; j++) {
        score += features[j] * weights[j];
      }
      
      scores.add(score);
    }

    // Apply softmax to get probabilities
    double maxScore = scores.reduce((a, b) => a > b ? a : b);
    List<double> expScores = scores.map((s) => exp(s - maxScore)).toList();
    double sumExp = expScores.reduce((a, b) => a + b);
    List<double> probabilities = expScores.map((e) => e / sumExp).toList();

    // Find predicted class
    int predictedIdx = 0;
    double maxProb = probabilities[0];
    for (int i = 1; i < probabilities.length; i++) {
      if (probabilities[i] > maxProb) {
        maxProb = probabilities[i];
        predictedIdx = i;
      }
    }

    // Get top 3 predictions
    List<Map<String, dynamic>> top3 = [];
    List<int> sortedIndices = List.generate(classes.length, (i) => i);
    sortedIndices.sort((a, b) => probabilities[b].compareTo(probabilities[a]));

    // Extract key words that contributed to classification
    List<String> topWords = _extractTopWords(processedText, features, tfidfParams);

    for (int i = 0; i < min(3, classes.length); i++) {
      int idx = sortedIndices[i];
      top3.add({
        'category': classes[idx],
        'confidence': probabilities[idx],
      });
    }

    return {
      'category': classes[predictedIdx],
      'confidence': maxProb,
      'top_3': top3,
      'top_words': topWords,
      'language': isArabic ? 'Arabic' : 'English',
      'all_probabilities': Map.fromIterables(
        classes.map((c) => c.toString()),
        probabilities
      ),
    };
  }

  // Extract top contributing words
  List<String> _extractTopWords(String text, List<double> features, Map<String, dynamic> tfidfParams) {
    List<String> words = text.split(' ').where((w) => w.isNotEmpty).toList();
    final vocabulary = Map<String, int>.from(tfidfParams['vocabulary']);
    
    Map<String, double> wordScores = {};
    for (var word in words) {
      if (vocabulary.containsKey(word)) {
        int idx = vocabulary[word]!;
        if (features[idx] > 0) {
          wordScores[word] = features[idx];
        }
      }
    }
    
    var sortedWords = wordScores.entries.toList()
      ..sort((a, b) => b.value.compareTo(a.value));
    
    return sortedWords.take(3).map((e) => e.key).toList();
  }

  // Get all categories
  List<String> getCategories() {
    if (!isLoaded) return [];
    return List<String>.from(classifierParamsEnglish!['classes']);
  }
}

import 'dart:async';
import 'dart:convert';

import 'package:expense_classifier_app/app_theme.dart';
import 'package:expense_classifier_app/expense_classifier.dart';
import 'package:expense_classifier_app/main.dart';
import 'package:expense_classifier_app/online_help.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

Future<List<Prediction>?> _noInternet(String _, {required bool voice}) async =>
    null;

Future<String?> _noAdvice(String _, Map<String, dynamic> __) async => null;

Future<void> classify(
  WidgetTester tester,
  String text, {
  AskOnline askOnline = _noInternet,
  bool? online = true, // null: the app has not asked the user yet
  bool settle = true, // false: the server has not answered yet
  Map<String, double> categoryBudgets = const {},
  AskAdvice askAdvice = _noAdvice,
}) async {
  SharedPreferences.setMockInitialValues({
    'expenses': json.encode({
      'expenses': [],
      'corrections': {},
      'budget': null,
      'online': online,
      'category_budgets': categoryBudgets,
    }),
  });
  await tester.pumpWidget(const SizedBox()); // close the app of an earlier call
  tester.view.physicalSize = const Size(1080, 9000); // everything is visible
  addTearDown(tester.view.reset);
  await tester.runAsync(() async {
    await tester.pumpWidget(MyApp(askOnline: askOnline, askAdvice: askAdvice));
    await Future<void>.delayed(const Duration(seconds: 1)); // the model loads
  });
  await tester.pump();
  await tester.enterText(find.byType(TextField).first, text);
  await tester.pump();
  await tester.tap(find.widgetWithText(FilledButton, 'Classify'));
  settle
      ? await tester.pumpAndSettle()
      : await tester.pump(const Duration(seconds: 3));
  expect(tester.takeException(), isNull);
}

void main() {
  testWidgets('classifies an expense and shows the steps', (tester) async {
    await classify(tester, 'payed electricity bill');

    expect(find.text('Utilities & Services'), findsWidgets);
    expect(find.text('How it was found'), findsOneWidget);
    expect(find.text('payed → paid'), findsOneWidget);
    expect(find.text('Not needed'), findsOneWidget);
    expect(find.textContaining(' ms on the phone'), findsOneWidget);
  });

  testWidgets('keeps the examples after an answer', (tester) async {
    await classify(tester, 'payed electricity bill');

    expect(find.text('Try another one'), findsOneWidget);
    await tester.tap(find.text('uber ride to airprot'));
    await tester.pumpAndSettle();
    expect(find.text('airprot → airport'), findsOneWidget);
  });

  testWidgets('says when the server does not answer', (tester) async {
    await classify(tester, 'دفعت 200 للراجل اللي صلح المواسير');

    expect(find.textContaining('The server did not answer'), findsOneWidget);
    expect(find.text('No help'), findsOneWidget);
  });

  testWidgets('writes Arabic from right to left', (tester) async {
    TextDirection? direction() =>
        tester.widget<TextField>(find.byType(TextField).first).textDirection;

    await classify(tester, 'دفعت 100 جنيه في Starbucks');
    expect(direction(), TextDirection.rtl);
    await classify(tester, 'Starbucks قهوة');
    expect(direction(), TextDirection.ltr);
  });

  testWidgets('shows every expense and the steps of each one', (tester) async {
    await classify(tester, 'lunch at KFC, uber home');

    expect(find.text('2 expenses found'), findsOneWidget);
    await tester.tap(find.text('uber home'));
    await tester.pumpAndSettle();
    expect(find.text('uber home'), findsNWidgets(2)); // the choice and step 1
  });

  testWidgets('asks for details when the text is not clear', (tester) async {
    await classify(tester, 'paid 200');

    expect(find.text('Add details'), findsOneWidget);
    expect(find.textContaining('Please add more details'), findsOneWidget);
    expect(find.textContaining('%'), findsNothing); // no guess is shown
  });

  testWidgets('uses the online answer when the phone is not sure', (
    tester,
  ) async {
    final asked = <String>[];
    Future<List<Prediction>?> online(String text, {required bool voice}) async {
      asked.add(text);
      return readAnswer('''{"expenses": [{
        "original_text": "$text", "corrected_text": "$text",
        "corrections_made": [], "spelling_source": "none",
        "category": "Utilities & Services", "message": null,
        "model_category": "Transportation", "confidence": 0.36,
        "language": "arabic", "llm_status": "corrected",
        "processing_time_ms": 812.4,
        "top_3_predictions": [{"category": "Transportation", "confidence": 0.36}]
      }]}''');
    }

    const text = 'دفعت 200 للراجل اللي صلح المواسير';
    await classify(tester, text, askOnline: online);
    expect(asked, [text]);
    expect(find.text('LLM corrected it'), findsOneWidget);
    expect(find.text('812 ms on the server'), findsOneWidget);

    await classify(tester, 'uber to the airport', askOnline: online);
    expect(asked, [text]); // the phone was sure: nothing was sent
  });

  testWidgets('saves an expense and shows it in History and Summary', (
    tester,
  ) async {
    await classify(tester, 'paid 150 EGP electricity bill');
    expect(find.text('Utilities & Services'), findsWidgets);

    await tester.tap(find.text('Save'));
    await tester.pumpAndSettle();
    expect(find.text('Saved. See it in History.'), findsOneWidget);

    await tester.tap(find.text('History'));
    await tester.pumpAndSettle();
    expect(find.text('150 EGP'), findsWidgets);
    expect(find.text('Today'), findsWidgets);

    await tester.tap(find.text('Summary'));
    await tester.pumpAndSettle();
    expect(find.text('150 EGP'), findsWidgets); // the total and its category
  });

  testWidgets('remembers a category the user changed', (tester) async {
    await classify(tester, 'uber to the airport');
    await tester.tap(find.byType(DropdownButtonFormField<String>));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Food & Dining').last);
    await tester.pumpAndSettle();
    await tester.tap(find.text('Save'));
    await tester.pumpAndSettle();

    await tester.enterText(find.byType(TextField).first, 'uber to the airport');
    await tester.tap(find.widgetWithText(FilledButton, 'Classify'));
    await tester.pumpAndSettle();
    expect(find.text('Your choice'), findsOneWidget);
  });

  testWidgets('does not save the same expense twice', (tester) async {
    await classify(tester, 'lunch at KFC, uber home');
    await tester.tap(find.text('Save'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('uber home'));
    await tester.pumpAndSettle();
    expect(
        find.text('Save'), findsOneWidget); // the second one is not saved yet

    await tester.tap(find.text('lunch at KFC').first);
    await tester.pumpAndSettle();
    expect(find.text('Save'), findsNothing);
    expect(find.text('Saved. See it in History.'), findsOneWidget);
  });

  testWidgets('a late online answer does not undo Saved', (tester) async {
    final answer = Completer<List<Prediction>?>();
    await classify(
      tester,
      'دفعت 200 للراجل اللي صلح المواسير',
      askOnline: (_, {required voice}) => answer.future,
      settle: false,
    );
    await tester.tap(find.text('Save'));
    await tester.pump(const Duration(seconds: 3));
    answer.complete(readAnswer(_plumber));
    await tester.pumpAndSettle();
    expect(find.text('Saved. See it in History.'), findsOneWidget);
    expect(find.text('Save'), findsNothing);
  });

  testWidgets('does not save a mistyped amount', (tester) async {
    await classify(tester, 'uber to the airport');
    await tester.enterText(find.byType(TextField).at(1), '12o');
    await tester.tap(find.text('Save'));
    await tester.pumpAndSettle();
    expect(find.textContaining('Enter a number'), findsOneWidget);
    expect(find.text('Saved. See it in History.'), findsNothing);
  });

  testWidgets('a mistyped budget does not remove the budget', (tester) async {
    await classify(tester, 'uber to the airport');
    await tester.tap(find.text('Summary'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Set a monthly budget'));
    await tester.pumpAndSettle();
    final field = find.descendant(
        of: find.byType(AlertDialog), matching: find.byType(TextField));
    await tester.enterText(field, '3o00');
    await tester.tap(find.text('Save budget'));
    await tester.pumpAndSettle();
    expect(find.textContaining('Enter a number'), findsOneWidget);
    await tester.enterText(field, '3000');
    await tester.tap(find.text('Save budget'));
    await tester.pumpAndSettle();
    expect(find.text('Budget 3,000 EGP'), findsOneWidget);
  });

  group('online help', () {
    var asked = 0;
    Future<List<Prediction>?> online(String _, {required bool voice}) async {
      asked++;
      return null;
    }

    setUp(() => asked = 0);

    testWidgets('sends nothing until the user agrees', (tester) async {
      await classify(tester, 'دفعت 200 للراجل اللي صلح المواسير',
          askOnline: online, online: null);
      expect(find.text('Use online help?'), findsOneWidget);
      expect(asked, 0);
      await tester.tap(find.text('Allow'));
      await tester.pumpAndSettle();
      expect(asked, 1);
    });

    testWidgets('remembers No after a restart', (tester) async {
      await classify(tester, 'دفعت 200 للراجل اللي صلح المواسير',
          askOnline: online, online: null);
      await tester.tap(find.text('Keep it on my phone'));
      await tester.pumpAndSettle();
      await tester.runAsync(() async {
        await Future<void>.delayed(const Duration(milliseconds: 50)); // saved
        await tester.pumpWidget(const SizedBox());
        await tester.pumpWidget(MyApp(askOnline: online)); // the same phone
        await Future<void>.delayed(const Duration(seconds: 1));
      });
      await tester.pump();
      await tester.enterText(
          find.byType(TextField).first, 'دفعت 200 للراجل اللي صلح المواسير');
      await tester.pump();
      await tester.tap(find.widgetWithText(FilledButton, 'Classify'));
      await tester.pumpAndSettle();
      expect(find.text('Use online help?'), findsNothing);
      expect(tester.widget<Switch>(find.byType(Switch)).value, false);
      expect(asked, 0);
    });
  });

  testWidgets('edits the amount and category of a saved expense', (
    tester,
  ) async {
    await classify(tester, 'paid 150 EGP electricity bill');
    await tester.tap(find.text('Save'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('History'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('150 EGP'));
    await tester.pumpAndSettle();
    expect(find.text('Edit expense'), findsOneWidget);
    expect(find.text('Date'), findsOneWidget);

    await tester.enterText(find.widgetWithText(TextField, 'Amount'), '175');
    await tester.tap(find.text('Save changes'));
    await tester.pumpAndSettle();
    expect(find.text('175 EGP'), findsOneWidget);
    expect(find.text('150 EGP'), findsNothing);
  });

  testWidgets('deletes from the edit screen, with Undo', (tester) async {
    await classify(tester, 'paid 150 EGP electricity bill');
    await tester.tap(find.text('Save'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('History'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('150 EGP'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Delete expense'));
    await tester.pumpAndSettle();
    expect(find.text('No expenses yet'), findsOneWidget);
    await tester.tap(find.text('Undo'));
    await tester.pumpAndSettle();
    expect(find.text('150 EGP'), findsOneWidget);
  });

  testWidgets('"Spent" starts at the left of its card', (tester) async {
    await classify(tester, 'uber to the airport');
    await tester.tap(find.text('Summary'));
    await tester.pumpAndSettle();
    expect(tester.getTopLeft(find.text('Spent')).dx,
        tester.getTopLeft(find.text('By category')).dx);
  });

  test('colours are easy to see', () {
    double contrast(Color a, Color b) {
      final l = [a.computeLuminance(), b.computeLuminance()]..sort();
      return (l[1] + .05) / (l[0] + .05);
    }

    // Letters
    for (final under in [Brand.page, Brand.card, Brand.field]) {
      for (final text in [
        Brand.ink,
        Brand.muted,
        Brand.goldText,
        Brand.greenText,
        Brand.redText,
      ]) {
        expect(contrast(text, under), greaterThan(4.5));
      }
    }
    for (final text in [
      Colors.white,
      Brand.onNavyMuted,
      Brand.gold,
      Brand.onNavyRed,
      Brand.onNavyGreen,
    ]) {
      expect(contrast(text, Brand.navy), greaterThan(4.5));
    }
    expect(contrast(Brand.navy, Brand.gold), greaterThan(4.5));
    // Edges of fields
    expect(contrast(Brand.edge, Brand.page), greaterThan(3));
    expect(contrast(Brand.edge, Brand.field), greaterThan(3));
  });

  testWidgets('every Arabic letter has a font', (tester) async {
    await classify(tester, 'uber to the airport');
    final arabic = find.byElementPredicate((e) =>
        e.widget is RichText &&
        RegExp(r'[\u0600-\u06FF]')
            .hasMatch((e.widget as RichText).text.toPlainText()));
    expect(arabic, findsWidgets);
    for (final e in arabic.evaluate()) {
      expect((e.widget as RichText).text.style?.fontFamilyFallback,
          contains('DejaVuSansArabic'));
    }
  });

  testWidgets('the Ask arrow is white on its navy button', (tester) async {
    await classify(tester, 'uber to the airport');
    await tester.tap(find.text('Ask'));
    await tester.pumpAndSettle();
    final arrow = tester.widget<RichText>(find.descendant(
        of: find.byIcon(Icons.arrow_upward), matching: find.byType(RichText)));
    expect(arrow.text.style?.color, Colors.white);
  });

  testWidgets('the bottom bar says which screen is open', (tester) async {
    final semantics = tester.ensureSemantics();
    await classify(tester, 'uber to the airport');
    await tester.tap(find.text('Summary'));
    await tester.pumpAndSettle();
    expect(
        tester.getSemantics(find.text('Summary')),
        containsSemantics(
            label: 'Summary',
            isButton: true,
            isSelected: true,
            hasTapAction: true));
    expect(tester.getSemantics(find.text('Ask')),
        containsSemantics(label: 'Ask', isButton: true, isSelected: false));
    semantics.dispose();
  });

  testWidgets('every screen fits a small phone with large letters', (
    tester,
  ) async {
    await classify(tester, 'paid 150 EGP electricity bill',
        categoryBudgets: {'Utilities & Services': 100});
    await tester.tap(find.text('Save'));
    await tester.pumpAndSettle();
    tester.view.physicalSize = const Size(320 * 3, 640 * 3);
    tester.platformDispatcher.textScaleFactorTestValue = 1.5;
    addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
    for (final tab in ['History', 'Summary', 'Ask', 'Classify']) {
      await tester.tap(find.text(tab));
      await tester.pumpAndSettle();
      expect(tester.takeException(), isNull, reason: tab);
    }
    await tester.drag(find.byType(ListView).first, const Offset(0, 2000));
    await tester.pumpAndSettle();
    final label = find.descendant(
        of: find.widgetWithText(FilledButton, 'Classify'),
        matching: find.text('Classify'));
    expect(tester.getSize(label).height, lessThan(40)); // on one line
  });

  testWidgets('warns about the category budget after saving', (tester) async {
    await classify(tester, 'paid 150 EGP electricity bill',
        categoryBudgets: {'Utilities & Services': 100});
    await tester.tap(find.text('Save'));
    await tester.pumpAndSettle();
    const passed = 'You passed your Utilities & Services budget by 50 EGP.';
    expect(find.text(passed), findsOneWidget);

    await tester.tap(find.text('Summary'));
    await tester.pumpAndSettle();
    expect(find.text('Budget warnings'), findsOneWidget);
    expect(find.text(passed), findsNWidgets(2)); // warnings and its bar
    expect(find.text('150 of 100 EGP'), findsOneWidget);
  });

  testWidgets('sets a budget for one category', (tester) async {
    await classify(tester, 'uber to the airport');
    await tester.tap(find.text('Summary'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Budget per category'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Food & Dining').last);
    await tester.pumpAndSettle();
    expect(find.text('Food & Dining budget'), findsOneWidget);
    final field = find.descendant(
        of: find.byType(AlertDialog), matching: find.byType(TextField));
    await tester.enterText(field, '1500');
    await tester.tap(find.text('Save budget'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Budget per category'));
    await tester.pumpAndSettle();
    expect(find.text('1,500 EGP'), findsOneWidget);
  });

  testWidgets('answers "can I afford it" on the phone', (tester) async {
    var sent = 0;
    await classify(tester, 'paid 150 EGP electricity bill', online: false,
        askAdvice: (_, __) async {
      sent++;
      return 'Yes.';
    });
    await tester.tap(find.text('Save'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Ask'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Where does most of my money go?'));
    await tester.pumpAndSettle();
    expect(find.textContaining('This month you spent 150 EGP'), findsOneWidget);
    expect(find.textContaining('Turn on Online help'), findsOneWidget);
    expect(sent, 0); // Online help is off: nothing leaves the phone
  });

  testWidgets('adds the LLM answer when Online help is on', (tester) async {
    Map<String, dynamic>? facts;
    await classify(tester, 'paid 150 EGP electricity bill',
        askAdvice: (_, f) async {
      facts = f;
      return 'Yes, you can.';
    });
    await tester.tap(find.text('Save'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Ask'));
    await tester.pumpAndSettle();
    await tester
        .tap(find.widgetWithText(ActionChip, 'Can I afford a 900 EGP jacket?'));
    await tester.pumpAndSettle();
    expect(find.text('In plain words (LLM)'), findsOneWidget);
    expect(find.text('Yes, you can.'), findsOneWidget);
    expect(facts!['spent_this_month'], 150);
    expect(jsonEncode(facts), isNot(contains('electricity'))); // no texts
  });
}

const _plumber = '''{"expenses": [{
  "original_text": "x", "corrected_text": "x",
  "corrections_made": [], "spelling_source": "none",
  "category": "Utilities & Services", "message": null,
  "model_category": "Transportation", "confidence": 0.36,
  "language": "arabic", "llm_status": "corrected", "processing_time_ms": 8.4,
  "top_3_predictions": [{"category": "Transportation", "confidence": 0.36}]
}]}''';

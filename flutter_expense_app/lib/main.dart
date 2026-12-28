import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'app_theme.dart';
import 'expense_classifier.dart';
import 'expense_store.dart';
import 'online_help.dart';
import 'screens/ask_screen.dart';
import 'screens/classify_screen.dart';
import 'screens/history_screen.dart';
import 'screens/summary_screen.dart';
import 'widgets.dart';

void main() => runApp(const MyApp());

class MyApp extends StatelessWidget {
  const MyApp({
    super.key,
    this.askOnline = askApi,
    this.askAdvice = askAdviceApi,
  });

  final AskOnline askOnline;
  final AskAdvice askAdvice;

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Smart Expense Classifier',
      debugShowCheckedModeBanner: false,
      theme: Brand.theme(),
      home: AnnotatedRegion<SystemUiOverlayStyle>(
        value: SystemUiOverlayStyle.dark, // dark clock on the light page
        child: HomeScreen(askOnline: askOnline, askAdvice: askAdvice),
      ),
    );
  }
}

class HomeScreen extends StatefulWidget {
  const HomeScreen({
    super.key,
    required this.askOnline,
    required this.askAdvice,
  });

  final AskOnline askOnline;
  final AskAdvice askAdvice;

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  late final Future<(ExpenseClassifier, ExpenseStore)> _ready = _load();
  int _tab = 0;

  Future<(ExpenseClassifier, ExpenseStore)> _load() async {
    final classifier = ExpenseClassifier(
      await rootBundle.loadString('assets/expense_model.json'),
    );
    // Saved on this phone only.
    final prefs = await SharedPreferences.getInstance();
    final store = await ExpenseStore.open(prefs);
    store.onChange = () {
      if (mounted) setState(() {});
    };
    if (store.problem != null && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          duration: const Duration(seconds: 10),
          content: Text(
            store.problem == StoreProblem.restored
                ? 'Your saved expenses could not be read, so the backup was '
                    'opened. Your last change may be missing.'
                : 'Your saved expenses could not be read, and there is no '
                    'backup. The damaged file is kept on this phone.',
          ),
        ),
      );
    }
    return (classifier, store);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      extendBody: true, // the screens pass behind the bottom bar
      body: SafeArea(
        bottom: false,
        child: Column(
          children: [
            const _Header(),
            Expanded(
              child: FutureBuilder(
                future: _ready,
                builder: (_, snapshot) {
                  if (snapshot.hasError) {
                    return const Center(
                      child: Text(
                        'The model file did not load. Install the app again.',
                      ),
                    );
                  }
                  final ready = snapshot.data;
                  if (ready == null) {
                    return const Center(child: CircularProgressIndicator());
                  }
                  final (classifier, store) = ready;
                  return IndexedStack(
                    index: _tab,
                    children: [
                      ClassifyScreen(
                        classifier: classifier,
                        askOnline: widget.askOnline,
                        store: store,
                      ),
                      HistoryScreen(
                        store: store,
                        categories: classifier.categories,
                      ),
                      SummaryScreen(
                        store: store,
                        categories: classifier.categories,
                      ),
                      AskScreen(
                        store: store,
                        classifier: classifier,
                        askAdvice: widget.askAdvice,
                      ),
                    ],
                  );
                },
              ),
            ),
          ],
        ),
      ),
      bottomNavigationBar: _BottomBar(
        selected: _tab,
        onSelect: (tab) => setState(() => _tab = tab),
      ),
    );
  }
}

/// A navy pill above the edge of the screen. A ring marks the open screen.
class _BottomBar extends StatelessWidget {
  const _BottomBar({required this.selected, required this.onSelect});

  final int selected;
  final ValueChanged<int> onSelect;

  static const _tabs = [
    (Icons.edit_note, 'Classify'),
    (Icons.receipt_long_outlined, 'History'),
    (Icons.pie_chart_outline, 'Summary'),
    (Icons.question_answer_outlined, 'Ask'),
  ];

  @override
  Widget build(BuildContext context) {
    return SafeArea(
      minimum: const EdgeInsets.fromLTRB(12, 6, 12, 12),
      child: Center(
        heightFactor: 1,
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 600),
          child: Material(
            color: Brand.navy,
            borderRadius: BorderRadius.circular(44),
            clipBehavior: Clip.antiAlias,
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 12),
              child: Row(
                children: [
                  for (final (i, (icon, label)) in _tabs.indexed)
                    Expanded(child: _tab(context, i, icon, label)),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }

  Widget _tab(BuildContext context, int i, IconData icon, String label) {
    final open = i == selected;
    return MergeSemantics(
      child: Semantics(
        button: true,
        selected: open,
        child: InkWell(
          onTap: () => onSelect(i),
          borderRadius: BorderRadius.circular(32),
          child: Padding(
            padding: const EdgeInsets.symmetric(vertical: 8),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                AnimatedContainer(
                  duration: motion(context, 250),
                  width: 44,
                  height: 44,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    border: Border.all(
                      width: 3,
                      color: open ? Brand.gold : Brand.gold.withAlpha(0),
                    ),
                  ),
                  child: Icon(
                    icon,
                    size: 22,
                    color: open ? Colors.white : Brand.onNavyMuted,
                  ),
                ),
                const SizedBox(height: 2),
                FittedBox(
                  fit: BoxFit.scaleDown,
                  child: Text(
                    label,
                    style: TextStyle(
                      fontSize: 12,
                      fontWeight: open ? FontWeight.w600 : FontWeight.w400,
                      color: open ? Colors.white : Brand.onNavyMuted,
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _Header extends StatelessWidget {
  const _Header();

  @override
  Widget build(BuildContext context) {
    return Container(
      margin: const EdgeInsets.symmetric(horizontal: 18),
      padding: const EdgeInsets.symmetric(vertical: 10),
      decoration: const BoxDecoration(
        border: Border(bottom: BorderSide(color: Brand.line)),
      ),
      child: const Row(
        children: [
          LogoCard(),
          SizedBox(width: 14),
          Expanded(
            child: Text(
              'Smart Expense Classifier',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.w600),
            ),
          ),
        ],
      ),
    );
  }
}

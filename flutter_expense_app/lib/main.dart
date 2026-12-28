import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import 'app_theme.dart';
import 'expense_classifier.dart';
import 'online_help.dart';
import 'screens/classify_screen.dart';
import 'widgets.dart';

void main() => runApp(const MyApp());

class MyApp extends StatelessWidget {
  const MyApp({super.key, this.askOnline = askApi});

  final AskOnline askOnline;

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Smart Expense Classifier',
      debugShowCheckedModeBanner: false,
      theme: Brand.theme(),
      home: HomeScreen(askOnline: askOnline),
    );
  }
}

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key, required this.askOnline});

  final AskOnline askOnline;

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  late final Future<ExpenseClassifier> _classifier = _load();

  Future<ExpenseClassifier> _load() async => ExpenseClassifier(
        await rootBundle.loadString('assets/expense_model.json'),
      );

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: DecoratedBox(
        decoration: const BoxDecoration(gradient: Brand.background),
        child: SafeArea(
          child: Column(
            children: [
              const _Header(),
              Expanded(
                child: FutureBuilder(
                  future: _classifier,
                  builder: (_, snapshot) {
                    if (snapshot.hasError) {
                      return const Center(
                        child: Text(
                          'The model file did not load. Install the app again.',
                        ),
                      );
                    }
                    final classifier = snapshot.data;
                    return classifier == null
                        ? const Center(child: CircularProgressIndicator())
                        : ClassifyScreen(
                            classifier: classifier,
                            askOnline: widget.askOnline,
                          );
                  },
                ),
              ),
            ],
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
      padding: const EdgeInsets.fromLTRB(16, 10, 16, 10),
      decoration: const BoxDecoration(
        border: Border(bottom: BorderSide(color: Brand.gold, width: 2)),
      ),
      child: const Row(
        children: [
          LogoCard(),
          SizedBox(width: 14),
          Expanded(
            child: Text(
              'Smart Expense Classifier',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
          ),
        ],
      ),
    );
  }
}

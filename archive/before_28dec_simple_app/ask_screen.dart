import 'package:flutter/material.dart';

import '../app_theme.dart';
import '../expense_classifier.dart';
import '../expense_store.dart';
import '../money_advice.dart';
import '../online_help.dart';
import '../widgets.dart';

/// "Can I afford it?": an answer from the saved numbers at once, then, with
/// Online help on, the same answer in plain words from the LLM.
class AskScreen extends StatefulWidget {
  const AskScreen({
    super.key,
    required this.store,
    required this.classifier,
    required this.askAdvice,
  });

  final ExpenseStore store;
  final ExpenseClassifier classifier;
  final AskAdvice askAdvice;

  @override
  State<AskScreen> createState() => _AskScreenState();
}

class _AskScreenState extends State<AskScreen> {
  static const _examples = [
    'Can I afford a 900 EGP jacket?',
    'How much can I still spend on food?',
    'Where does most of my money go?',
    'هقدر أشتري موبايل ب 5000؟',
  ];

  final _question = TextEditingController();
  String? _asked;
  Advice? _advice;
  String? _llm;
  bool _waiting = false;
  int _round = 0; // an older LLM answer must not replace a newer question

  @override
  void dispose() {
    _question.dispose();
    super.dispose();
  }

  Future<void> _ask([String? text]) async {
    final question = (text ?? _question.text).trim();
    if (question.isEmpty) return;
    _question.text = question;
    FocusScope.of(context).unfocus();
    final today = DateTime.now();
    final p = widget.classifier.predict(question);
    final category = p.isSure && p.category != 'Income' ? p.category : null;
    final round = ++_round;
    final online = widget.store.onlineHelp == true;
    setState(() {
      _asked = question;
      _advice = localAdvice(question, widget.store, today, category: category);
      _llm = null;
      _waiting = online;
    });
    if (!online) return;
    final facts = moneyFacts(widget.store, today)
      ..['app_answer'] = _advice!.text;
    final answer = await widget.askAdvice(question, facts);
    if (!mounted || round != _round) return;
    setState(() {
      _llm = answer;
      _waiting = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    final advice = _advice;
    return SafeArea(
      bottom: false,
      child: ListView(
        padding: screenPadding(context),
        children: [
          const Text(
            'Ask about your money',
            style: Brand.heading,
          ),
          const Text(
            'Answers come from the expenses you saved this month.',
            style: TextStyle(color: Brand.muted),
          ),
          const SizedBox(height: 14),
          TextField(
            controller: _question,
            maxLength: 300,
            textInputAction: TextInputAction.send,
            onSubmitted: (_) => _ask(),
            decoration: InputDecoration(
              hintText: 'Can I afford a 900 EGP jacket?',
              fillColor: Brand.card,
              suffixIcon: Padding(
                padding: const EdgeInsets.all(6),
                child: IconButton.filled(
                  tooltip: 'Ask',
                  style: IconButton.styleFrom(foregroundColor: Colors.white),
                  icon: const Icon(Icons.arrow_upward),
                  onPressed: _ask,
                ),
              ),
            ),
          ),
          Wrap(
            spacing: 8,
            runSpacing: 4,
            children: [
              for (final example in _examples)
                ActionChip(
                  label: Text(example, textDirection: directionOf(example)),
                  onPressed: () => _ask(example),
                ),
            ],
          ),
          if (advice != null) ...[
            const SizedBox(height: 16),
            Panel(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    _asked!,
                    textDirection: directionOf(_asked!),
                    style: const TextStyle(color: Brand.muted),
                  ),
                  const SizedBox(height: 10),
                  _Verdict(advice),
                  const SizedBox(height: 14),
                  if (_waiting)
                    const Row(
                      children: [
                        SizedBox(
                          width: 16,
                          height: 16,
                          child: CircularProgressIndicator(strokeWidth: 2),
                        ),
                        SizedBox(width: 10),
                        Text('Asking the LLM…',
                            style: TextStyle(color: Brand.muted)),
                      ],
                    )
                  else if (_llm != null) ...[
                    const Text(
                      'In plain words (LLM)',
                      style: TextStyle(
                          color: Brand.goldText, fontWeight: FontWeight.bold),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      _llm!,
                      textDirection: directionOf(_llm!),
                      style: const TextStyle(height: 1.4),
                    ),
                  ] else if (widget.store.onlineHelp == true)
                    const Text(
                      'The server did not answer. The answer above is from '
                      'your numbers.',
                      style: TextStyle(color: Brand.muted),
                    )
                  else
                    const Text(
                      'Turn on Online help in the Classify tab to get this '
                      'answer in plain words from the LLM.',
                      style: TextStyle(color: Brand.muted),
                    ),
                ],
              ),
            ),
          ],
          const SizedBox(height: 14),
          const Text(
            'With Online help on, only your question and this month\'s totals '
            'and budgets are sent, never the texts of your expenses. This is '
            'a guide, not financial advice.',
            style: TextStyle(color: Brand.muted, fontSize: 12),
          ),
        ],
      ),
    );
  }
}

class _Verdict extends StatelessWidget {
  const _Verdict(this.advice);

  final Advice advice;

  @override
  Widget build(BuildContext context) {
    final (icon, color) = switch (advice.verdict) {
      Verdict.yes => (Icons.check_circle, Brand.greenText),
      Verdict.careful => (Icons.warning_amber_rounded, Brand.goldText),
      Verdict.no => (Icons.cancel, Brand.redText),
      Verdict.unknown => (Icons.help_outline, Brand.muted),
      Verdict.info => (Icons.insights, Brand.navySoft),
    };
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Icon(icon, color: color, size: 26),
        const SizedBox(width: 10),
        Expanded(
          child: Text(
            advice.text,
            style: const TextStyle(
              fontSize: 17,
              height: 1.4,
              fontWeight: FontWeight.w600,
            ),
          ),
        ),
      ],
    );
  }
}

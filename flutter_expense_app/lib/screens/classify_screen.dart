import 'dart:math';

import 'package:flutter/material.dart';

import '../app_theme.dart';
import '../expense_classifier.dart';
import '../online_help.dart';
import '../voice_button.dart';
import '../widgets.dart';

/// Write or say an expense, and see how its category was found.
///
/// The phone answers first. When it is not sure, or the text was spoken, the app
/// also asks the API, which can use the LLMs.
class ClassifyScreen extends StatefulWidget {
  const ClassifyScreen({
    super.key,
    required this.classifier,
    required this.askOnline,
  });

  final ExpenseClassifier classifier;
  final AskOnline askOnline;

  @override
  State<ClassifyScreen> createState() => _ClassifyScreenState();
}

class _ClassifyScreenState extends State<ClassifyScreen> {
  static const _examples = [
    'bought fruits and vegatiables, then uber home',
    'دفعت 100 جنيه في Starbucks',
    'ركبت ميكروباص للجامعة',
    'uber ride to airprot',
    'دفعت 200 للراجل اللي صلح المواسير',
    'paid 200',
  ];

  final _text = TextEditingController();
  final _focus = FocusNode();
  final _scroll = ScrollController();
  List<Prediction> _found = [];
  int _chosen = 0;
  int _request = 0; // an old answer must not replace a newer one
  bool _asking = false;
  bool _online = true;
  bool _animate = true; // light the steps one by one, only for a new sentence
  String? _status; // from the microphone or the server

  @override
  void initState() {
    super.initState();
    _text.addListener(() => setState(() {})); // the button needs text
  }

  @override
  void dispose() {
    _text.dispose();
    _focus.dispose();
    _scroll.dispose();
    super.dispose();
  }

  Future<void> _classify({bool voice = false}) async {
    final text = _text.text.trim();
    if (text.isEmpty) return;
    FocusScope.of(context).unfocus();
    if (_scroll.hasClients) _scroll.jumpTo(0);
    final request = ++_request;
    final found = widget.classifier.predictAll(text);
    final ask = _online && (voice || found.any((p) => !p.isSure));
    setState(() {
      _found = found;
      _chosen = 0;
      _animate = true;
      _asking = ask;
      _status = null;
    });
    if (!ask) return;

    final better = await widget.askOnline(text, voice: voice);
    if (!mounted || request != _request) return;
    setState(() {
      _asking = false;
      if (better != null && better.isNotEmpty) {
        _found = better;
        _chosen = 0;
        _animate = true;
      } else {
        _status = 'The server did not answer. This is the answer of the phone.';
      }
    });
  }

  void _use(String text, {bool voice = false}) {
    _text.text = text.length > 500 ? text.substring(0, 500) : text;
    _classify(voice: voice);
  }

  void _clear() {
    _text.clear();
    setState(() {
      _request++;
      _found = [];
      _asking = false;
      _status = null;
    });
  }

  @override
  Widget build(BuildContext context) {
    final hasText = _text.text.trim().isNotEmpty;
    final result = _found.isEmpty ? null : _found[_chosen];
    return Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 600),
        child: ListView(
          controller: _scroll,
          padding: const EdgeInsets.all(18),
          children: [
            const Text(
              'What did you pay for?',
              style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold),
            ),
            const Text(
              'Write it or say it, in Arabic, English or both.',
              style: TextStyle(color: Brand.muted),
            ),
            const SizedBox(height: 14),
            TextField(
              controller: _text,
              focusNode: _focus,
              maxLength: 500,
              minLines: 1,
              maxLines: 3, // a long sentence stays readable
              keyboardType: TextInputType.text, // Enter still classifies
              textDirection: hasText ? directionOf(_text.text) : null,
              textInputAction: TextInputAction.done,
              onSubmitted: (_) => _classify(),
              decoration: InputDecoration(
                hintText: 'Starbucks coffee / دفعت فاتورة النت',
                counterText: '',
                suffixIcon: hasText
                    ? IconButton(
                        icon: const Icon(Icons.close),
                        tooltip: 'Clear',
                        onPressed: _clear,
                      )
                    : null,
              ),
            ),
            const SizedBox(height: 12),
            Row(
              children: [
                VoiceButton(
                  onHeard: (text) => _use(text, voice: true),
                  onStatus: (status) => setState(() => _status = status),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: FilledButton(
                    onPressed: hasText ? _classify : null,
                    child: const Text('Classify'),
                  ),
                ),
              ],
            ),
            if (_status != null)
              Padding(
                padding: const EdgeInsets.only(top: 10),
                child: Text(
                  _status!,
                  style: const TextStyle(color: Brand.goldLight),
                ),
              ),
            const SizedBox(height: 14),
            if (_asking)
              const Padding(
                padding: EdgeInsets.only(bottom: 12),
                child: Row(
                  children: [
                    SizedBox.square(
                      dimension: 16,
                      child: CircularProgressIndicator(strokeWidth: 2),
                    ),
                    SizedBox(width: 10),
                    Expanded(child: Text('Asking the LLM for help...')),
                  ],
                ),
              ),
            if (_found.length > 1) _Choices(_found, _chosen, _choose),
            if (result != null)
              Rise(
                key: ObjectKey(result),
                child: Column(
                  children: [
                    if (result.category == null)
                      _AskForDetails(result, onAdd: _focus.requestFocus)
                    else
                      _Result(result, result.category!),
                    const SizedBox(height: 14),
                    _Steps(result, animate: _animate),
                    const SizedBox(height: 18),
                  ],
                ),
              ),
            if (result != null) ...[
              const Text(
                'Try another one',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 8),
            ],
            _Examples(_examples, onUse: _use),
            const SizedBox(height: 10),
            SwitchListTile(
              value: _online,
              onChanged: (on) => setState(() => _online = on),
              contentPadding: EdgeInsets.zero,
              title: const Text('Online help'),
              subtitle: const Text(
                'Sends spoken and unclear sentences to the project server. '
                'Turn it off to keep everything on the phone.',
                style: TextStyle(color: Brand.muted),
              ),
            ),
          ],
        ),
      ),
    );
  }

  void _choose(int index) => setState(() {
        _chosen = index;
        _animate = false;
      });
}

class _Examples extends StatelessWidget {
  const _Examples(this.examples, {required this.onUse});

  final List<String> examples;
  final ValueChanged<String> onUse;

  @override
  Widget build(BuildContext context) {
    return Wrap(
      spacing: 8,
      runSpacing: 4,
      children: [
        for (final example in examples)
          ActionChip(
            label: Text(example, textDirection: directionOf(example)),
            backgroundColor: Brand.card,
            side: const BorderSide(color: Brand.line),
            onPressed: () => onUse(example),
          ),
      ],
    );
  }
}

/// Every expense of the sentence. Tap one to see its steps.
class _Choices extends StatelessWidget {
  const _Choices(this.found, this.chosen, this.onChoose);

  final List<Prediction> found;
  final int chosen;
  final ValueChanged<int> onChoose;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          '${found.length} expenses found',
          style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
        ),
        const SizedBox(height: 8),
        for (final (index, p) in found.indexed)
          Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: Semantics(
              button: true,
              selected: index == chosen,
              child: Material(
                color: index == chosen ? Brand.navyLight : Brand.card,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(12),
                  side: BorderSide(
                    color: index == chosen ? Brand.gold : Brand.line,
                  ),
                ),
                clipBehavior: Clip.antiAlias,
                child: InkWell(
                  onTap: () => onChoose(index),
                  child: Padding(
                    padding: const EdgeInsets.all(12),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        Text(p.text, textDirection: directionOf(p.text)),
                        const SizedBox(height: 6),
                        if (p.category != null)
                          Align(
                            alignment: Alignment.centerLeft,
                            child: CategoryPill(p.category!),
                          ),
                      ],
                    ),
                  ),
                ),
              ),
            ),
          ),
        const SizedBox(height: 6),
      ],
    );
  }
}

/// The text does not say what the money was for.
class _AskForDetails extends StatelessWidget {
  const _AskForDetails(this.prediction, {required this.onAdd});

  final Prediction prediction;
  final VoidCallback onAdd;

  @override
  Widget build(BuildContext context) {
    final arabic =
        prediction.language == 'Arabic' || prediction.language == 'Mixed';
    return Directionality(
      textDirection: arabic ? TextDirection.rtl : TextDirection.ltr,
      child: Panel(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Icon(Icons.help_outline, color: Brand.goldLight),
                const SizedBox(width: 10),
                Expanded(
                  child: Text(
                    prediction.message ?? 'Please add more details.',
                    style: const TextStyle(fontSize: 16, height: 1.5),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 14),
            FilledButton(
              onPressed: onAdd,
              child: Text(arabic ? 'أضف التفاصيل' : 'Add details'),
            ),
          ],
        ),
      ),
    );
  }
}

class _Result extends StatelessWidget {
  const _Result(this.prediction, this.category);

  final Prediction prediction;
  final String category;

  @override
  Widget build(BuildContext context) {
    final p = prediction;
    final checked = p.help == Help.confirmed || p.help == Help.corrected;
    return Panel(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              CircleAvatar(
                radius: 26,
                backgroundColor: Brand.categoryColor(category),
                child: Icon(
                  Brand.categoryIcon(category),
                  color: Brand.navyDark,
                ),
              ),
              const SizedBox(width: 14),
              Expanded(
                child: Text(
                  category,
                  style: const TextStyle(
                    fontSize: 21,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ),
            ],
          ),
          if (!p.isSure && !checked) ...[
            const SizedBox(height: 10),
            const Text(
              'Not sure about this one. Please check the category.',
              style: TextStyle(color: Brand.goldLight),
            ),
          ],
          const SizedBox(height: 14),
          for (final (index, choice) in p.top3.indexed)
            GrowingBar(
              name: choice.key,
              value: choice.value,
              label: _percent(choice.value),
              color: index == 0 ? Brand.gold : Brand.blue,
            ),
          const SizedBox(height: 8),
          Text(
            [
              'How sure our own model is about its first three choices.',
              if (p.keyWords.isNotEmpty)
                'Words that helped: ${p.keyWords.join(', ')}',
            ].join('\n'),
            style: const TextStyle(color: Brand.muted, height: 1.5),
          ),
        ],
      ),
    );
  }
}

String _percent(double value) => '${(value * 100).toStringAsFixed(1)}%';

/// What each step of the pipeline did, lit one after the other.
class _Steps extends StatelessWidget {
  const _Steps(this.prediction, {required this.animate});

  final Prediction prediction;
  final bool animate;

  static const _help = {
    Help.offline: ('No help', 'Only the model on the phone answered'),
    Help.notNeeded: ('Not needed', 'Our model is sure enough'),
    Help.confirmed: ('LLM agreed', 'It chose the same category'),
    Help.corrected: ('LLM corrected it', 'It chose another category'),
    Help.unclear: ('Not clear', 'It does not say what you paid for'),
    Help.unavailable: ('LLM not available', 'The language models were used'),
    Help.disabled: ('LLM is off', 'The language models were used'),
  };

  @override
  Widget build(BuildContext context) {
    final p = prediction;
    final help = _help[p.help]!;
    final steps = [
      (Icons.edit, 'Text', p.text, 'What you wrote or said'),
      (
        Icons.spellcheck,
        'Spelling',
        p.corrections.isEmpty ? 'No change' : p.corrections.join(', '),
        p.corrections.isEmpty
            ? 'No mistake found'
            : p.spelledByLlm
                ? 'Fixed by an LLM'
                : 'Fixed without an LLM',
      ),
      (Icons.translate, 'Language', p.language, 'Arabic, English or mixed'),
      (
        Icons.memory,
        'Our model',
        p.category == null ? 'No clear category' : p.modelCategory,
        p.category == null
            ? 'Not enough information'
            : '${_percent(p.confidence)} sure',
      ),
      (Icons.support_agent, 'Help', help.$1, help.$2),
      (
        Icons.check_circle,
        'Answer',
        p.category ?? 'More details needed',
        '${max(1, p.milliseconds.round())} ms on the '
            '${p.onServer ? 'server' : 'phone'}',
      ),
    ];
    return Panel(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text(
            'How it was found',
            style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 12),
          TweenAnimationBuilder<double>(
            tween: Tween(begin: 0, end: steps.length.toDouble()),
            duration: motion(context, animate ? 2100 : 0),
            builder: (_, lit, __) => Column(
              children: [
                for (final (index, (icon, name, value, detail))
                    in steps.indexed)
                  Opacity(
                    opacity: (lit - index).clamp(0.15, 1.0),
                    child: _Step(
                      icon,
                      name,
                      value,
                      detail,
                      look: switch (name) {
                        'Answer' when p.category != null => _Look.answer,
                        'Answer' => _Look.stopped,
                        'Help' when p.help == Help.notNeeded => _Look.skipped,
                        _ => _Look.normal,
                      },
                      last: index == steps.length - 1,
                    ),
                  ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

/// As on the dashboard: gold for the answer, an outline for a step that did not run.
enum _Look { normal, skipped, answer, stopped }

class _Step extends StatelessWidget {
  const _Step(
    this.icon,
    this.name,
    this.value,
    this.detail, {
    required this.look,
    required this.last,
  });

  final IconData icon;
  final String name;
  final String value;
  final String detail;
  final _Look look;
  final bool last;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: EdgeInsets.only(bottom: last ? 0 : 14),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            width: 34,
            height: 34,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              color: switch (look) {
                _Look.answer => Brand.gold,
                _Look.normal => Brand.navyLight,
                _ => null,
              },
              border: switch (look) {
                _Look.skipped => Border.all(color: Brand.muted),
                _Look.stopped => Border.all(color: Brand.gold, width: 2),
                _ => null,
              },
            ),
            child: Icon(
              icon,
              size: 18,
              color: switch (look) {
                _Look.answer => Brand.navyDark,
                _Look.skipped => Brand.muted,
                _ => Brand.goldLight,
              },
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  name,
                  style: const TextStyle(color: Brand.muted, fontSize: 13),
                ),
                Text(
                  value,
                  textDirection: directionOf(value),
                  textAlign: TextAlign.left, // under its label
                  style: const TextStyle(
                    fontSize: 16,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                Text(
                  detail,
                  style: const TextStyle(color: Brand.muted, fontSize: 13),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

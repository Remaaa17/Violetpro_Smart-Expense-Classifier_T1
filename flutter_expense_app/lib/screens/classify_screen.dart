import 'package:flutter/material.dart';

import '../app_theme.dart';
import '../expense_classifier.dart';
import '../budget.dart';
import '../expense_store.dart';
import '../money.dart';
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
    required this.store,
  });

  final ExpenseClassifier classifier;
  final AskOnline askOnline;
  final ExpenseStore store;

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
  final _saved = <Prediction, Expense>{}; // what was saved from this answer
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
    final found = _withUserChoices(widget.classifier.predictAll(text));
    final unsure = voice || found.any((p) => !p.isSure && p.help != Help.user);
    final ask = unsure && widget.store.onlineHelp == true;
    setState(() {
      _found = found;
      _saved.clear();
      _chosen = 0;
      _asking = ask;
      _status = null;
    });
    if (unsure && widget.store.onlineHelp == null) {
      if (!await _askPermission() || !mounted || request != _request) return;
      setState(() => _asking = true);
    } else if (!ask) {
      return;
    }

    final better = await widget.askOnline(text, voice: voice);
    if (!mounted || request != _request) return;
    setState(() {
      _asking = false;
      // A new answer would offer Save again for what is already saved.
      if (_saved.isNotEmpty) return;
      if (better != null && better.isNotEmpty) {
        _found = _withUserChoices(better);
        _chosen = 0;
      } else {
        _status = 'Online help did not answer, so the phone answered on its own.';
      }
    });
  }

  /// Asked once, before the first sentence leaves the phone.
  Future<bool> _askPermission() async {
    final agreed = await showDialog<bool>(
      context: context,
      builder: (dialog) => AlertDialog(
        title: const Text('Use online help?'),
        content: const Text(
          'The app is not sure about this one. With online help, spoken and '
          'unclear sentences are checked online for a better answer. '
          'Your saved expenses stay on your phone.\n\n'
          'You can change this at the bottom of this screen.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(dialog, false),
            child: const Text('Keep it on my phone'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(dialog, true),
            child: const Text('Allow'),
          ),
        ],
      ),
    );
    if (agreed != null) widget.store.setOnlineHelp(agreed);
    return agreed ?? false; // closed without an answer: ask again next time
  }

  /// A category the user chose before wins over the model and the LLM.
  List<Prediction> _withUserChoices(List<Prediction> found) => [
        for (final p in found)
          switch (
              p.category == null ? null : widget.store.correctionFor(p.text)) {
            final String chosen => p.chosenByUser(chosen),
            null => p,
          },
      ];

  void _use(String text, {bool voice = false}) {
    _text.text = text.length > 500 ? text.substring(0, 500) : text;
    _classify(voice: voice);
  }

  void _clear() {
    _text.clear();
    setState(() {
      _request++;
      _found = [];
      _saved.clear();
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
          padding: screenPadding(context),
          children: [
            const Text(
              'What did you pay for?',
              style: Brand.heading,
            ),
            const Text(
              'Write it or say it, in Arabic, English or both.',
              style: TextStyle(color: Brand.muted),
            ),
            const SizedBox(height: 16),
            Panel(
              child: Column(
                children: [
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
                      hintText: 'Starbucks / دفعت فاتورة النت',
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
                  LayoutBuilder(
                    builder: (context, box) {
                      final voice = VoiceButton(
                        onHeard: (text) => _use(text, voice: true),
                        onStatus: (status) => setState(() => _status = status),
                      );
                      final classify = FilledButton(
                        onPressed: hasText ? _classify : null,
                        child: const Text('Classify'),
                      );
                      // Narrow, or large letters: the button needs its own row
                      if (box.maxWidth <
                          MediaQuery.textScalerOf(context).scale(260)) {
                        return Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            Align(
                              alignment: Alignment.centerLeft,
                              child: voice,
                            ),
                            const SizedBox(height: 10),
                            classify,
                          ],
                        );
                      }
                      return Row(
                        children: [
                          voice,
                          const SizedBox(width: 8),
                          Expanded(child: classify),
                        ],
                      );
                    },
                  ),
                ],
              ),
            ),
            if (_status != null)
              Padding(
                padding: const EdgeInsets.only(top: 10),
                child: Text(
                  _status!,
                  style: const TextStyle(color: Brand.goldText),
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
                    Expanded(child: Text('Getting online help...')),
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
                    else ...[
                      _Result(result, result.category!),
                      const SizedBox(height: 14),
                      _SaveCard(
                        result,
                        categories: widget.classifier.categories,
                        store: widget.store,
                        saved: _saved[result],
                        onSaved: (e) => setState(() => _saved[result] = e),
                      ),
                    ],
                    const SizedBox(height: 18),
                  ],
                ),
              ),
            if (result != null) ...[
              const Text(
                'Try another one',
                style: Brand.section,
              ),
              const SizedBox(height: 8),
            ],
            _Examples(_examples, onUse: _use),
            const SizedBox(height: 10),
            Panel(
              child: SwitchListTile(
                value: widget.store.onlineHelp ?? false,
                onChanged: widget.store.setOnlineHelp,
                contentPadding: EdgeInsets.zero,
                title: const Text('Online help', style: Brand.section),
                subtitle: const Text(
                  'Checks spoken and unclear sentences online for a better '
                  'answer. Turn it off to keep everything on the phone.',
                  style: TextStyle(color: Brand.muted),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  void _choose(int index) => setState(() => _chosen = index);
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
          style: Brand.section,
        ),
        const SizedBox(height: 8),
        for (final (index, p) in found.indexed)
          Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: Semantics(
              button: true,
              selected: index == chosen,
              child: Material(
                color: Brand.card,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(24),
                  side: BorderSide(
                    width: index == chosen ? 2.5 : 1,
                    color: index == chosen ? Brand.navy : Brand.line,
                  ),
                ),
                clipBehavior: Clip.antiAlias,
                child: InkWell(
                  onTap: () => onChoose(index),
                  child: Padding(
                    padding: const EdgeInsets.all(16),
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
                const Icon(Icons.help_outline, color: Brand.goldText),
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
    final checked = p.help == Help.confirmed ||
        p.help == Help.corrected ||
        p.help == Help.user;
    return Column(
      children: [
        Panel(
          color: Brand.gold,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  CircleAvatar(
                    radius: 26,
                    backgroundColor: Brand.navy,
                    child: Icon(
                      Brand.categoryIcon(category),
                      color: Colors.white,
                    ),
                  ),
                  const SizedBox(width: 14),
                  Expanded(child: Text(category, style: _big)),
                ],
              ),
              if (!p.isSure && !checked) ...[
                const SizedBox(height: 12),
                const Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Icon(Icons.help_outline, size: 20),
                    SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        'Not sure about this one. Please check the category.',
                      ),
                    ),
                  ],
                ),
              ],
            ],
          ),
        ),
      ],
    );
  }

  static const _big = TextStyle(
    fontSize: 24,
    letterSpacing: -0.4,
    fontWeight: FontWeight.w600,
  );
}

/// Saves the expense on the phone. Changing the category here teaches the app.
class _SaveCard extends StatefulWidget {
  const _SaveCard(
    this.prediction, {
    required this.categories,
    required this.store,
    required this.saved,
    required this.onSaved,
  });

  final Prediction prediction;
  final List<String> categories;
  final ExpenseStore store;

  /// The expense this card already saved, or null.
  final Expense? saved;
  final ValueChanged<Expense> onSaved;

  @override
  State<_SaveCard> createState() => _SaveCardState();
}

class _SaveCardState extends State<_SaveCard> {
  late final Money? _found = findAmount(widget.prediction.text);
  final _form = GlobalKey<FormState>();
  late final _amount = TextEditingController(
    text: amountForField(
      widget.saved == null ? _found?.amount : widget.saved!.amount,
    ),
  );
  late String _currency =
      widget.saved?.currency ?? _found?.currency ?? ExpenseStore.spending;
  late String _category = widget.saved?.category ?? widget.prediction.category!;

  bool get _saved => widget.saved != null;

  @override
  void dispose() {
    _amount.dispose();
    super.dispose();
  }

  void _save() {
    if (!_form.currentState!.validate()) return;
    final expense = widget.store.add(
      text: widget.prediction.text,
      category: _category,
      modelCategory: widget.prediction.category!,
      amount: readAmount(_amount.text),
      currency: _currency,
    );
    widget.onSaved(expense);
  }

  @override
  Widget build(BuildContext context) {
    final changed = _category != widget.prediction.category;
    return Panel(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          const Text(
            'Save this expense',
            style: Brand.section,
          ),
          const SizedBox(height: 12),
          Form(
            key: _form,
            child: AmountRow(
              controller: _amount,
              enabled: !_saved,
              hint: _found == null ? 'No amount in the text' : null,
              currency: _currency,
              onCurrency: (c) => setState(() => _currency = c),
            ),
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<String>(
            initialValue: _category,
            isExpanded: true,
            decoration: const InputDecoration(labelText: 'Category'),
            onChanged:
                _saved ? null : (value) => setState(() => _category = value!),
            items: [
              for (final c in widget.categories)
                DropdownMenuItem(value: c, child: Text(c)),
            ],
          ),
          if (changed && !_saved)
            const Padding(
              padding: EdgeInsets.only(top: 8),
              child: Text(
                'The app will use this category the next time you write this.',
                style: TextStyle(color: Brand.goldText),
              ),
            ),
          const SizedBox(height: 12),
          FilledButton.icon(
            onPressed: _saved ? null : _save,
            icon: Icon(_saved ? Icons.check : Icons.save),
            label: Text(_saved ? 'Saved. See it in History.' : 'Save'),
          ),
          // What this expense means for the budgets of this month
          if (_saved && _isThisMonth(widget.saved!.date))
            for (final b in widget.store.budgets(DateTime.now()))
              if (b.name == monthlyBudget || b.name == widget.saved!.category)
                BudgetNote(b),
        ],
      ),
    );
  }
}

bool _isThisMonth(DateTime date) {
  final now = DateTime.now();
  return date.year == now.year && date.month == now.month;
}


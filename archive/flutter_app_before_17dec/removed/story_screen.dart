import 'package:flutter/material.dart';

import '../app_theme.dart';
import '../data/story.dart';
import '../widgets.dart';

/// The story of the project, one page at a time, like the presentation.
class StoryScreen extends StatefulWidget {
  const StoryScreen({super.key});

  @override
  State<StoryScreen> createState() => _StoryScreenState();
}

class _StoryScreenState extends State<StoryScreen> {
  static const _pages = [
    _StoryPage(
      tag: 'Start',
      title: 'A story in seven steps',
      text:
          'How a classifier learned to read expenses in two languages, and '
          'to be honest about what it does not know.',
      child: _Start(),
    ),
    _StoryPage(
      tag: 'The journey',
      title: 'Five weeks, one step harder each time',
      text: 'Choose a week.',
      child: _Journey(),
    ),
    _StoryPage(
      tag: 'The data',
      title: 'One public dataset, seven that I generated',
      text: 'Choose a dataset to read a real row.',
      child: _Data(),
    ),
    _StoryPage(
      tag: 'The models',
      title: 'Twelve models on the same English data',
      text:
          'Gold is the one I kept: almost the best, fast, and it can say '
          'how sure it is.',
      child: _Models(),
    ),
    _StoryPage(
      tag: 'The turning point',
      title: 'When 100% is a red flag',
      text: 'The scores were perfect, but real sentences failed.',
      child: _Truth(),
    ),
    _StoryPage(
      tag: 'The final model',
      title: 'When should it ask for help?',
      text: 'Move the limit to see what happens to 199 new sentences.',
      child: _Confidence(),
    ),
    _StoryPage(
      tag: 'What I learned',
      title: 'Three lessons',
      child: _Lessons(),
    ),
  ];

  final _controller = PageController();
  int _page = 0;

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _go(int page) {
    final duration = motion(context, 400);
    if (duration == Duration.zero) {
      _controller.jumpToPage(page);
    } else {
      _controller.animateToPage(
        page,
        duration: duration,
        curve: Curves.easeOut,
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        TweenAnimationBuilder<double>(
          tween: Tween(end: (_page + 1) / _pages.length),
          duration: motion(context, 400),
          builder: (_, value, __) => LinearProgressIndicator(
            value: value,
            minHeight: 4,
            color: Brand.gold,
            backgroundColor: Brand.deep,
          ),
        ),
        Expanded(
          child: PageView(
            controller: _controller,
            onPageChanged: (page) => setState(() => _page = page),
            children: _pages,
          ),
        ),
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 4, 16, 10),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              FilledButton(
                onPressed: _page == 0 ? null : () => _go(_page - 1),
                child: const Text('Back'),
              ),
              Text(
                '${_page + 1} / ${_pages.length}',
                style: const TextStyle(color: Brand.muted),
              ),
              FilledButton(
                onPressed: _page == _pages.length - 1
                    ? null
                    : () => _go(_page + 1),
                child: const Text('Next'),
              ),
            ],
          ),
        ),
      ],
    );
  }
}

class _StoryPage extends StatelessWidget {
  const _StoryPage({
    required this.tag,
    required this.title,
    required this.child,
    this.text,
  });

  final String tag;
  final String title;
  final String? text;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    final text = this.text;
    return Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 600),
        child: ListView(
          padding: const EdgeInsets.all(18),
          children: [
            Align(
              alignment: Alignment.centerLeft,
              child: Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 12,
                  vertical: 4,
                ),
                decoration: BoxDecoration(
                  color: Brand.goldLight,
                  borderRadius: BorderRadius.circular(99),
                ),
                child: Text(
                  tag,
                  style: const TextStyle(
                    color: Brand.navyDark,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ),
            ),
            const SizedBox(height: 12),
            Container(
              padding: const EdgeInsets.only(left: 12),
              decoration: const BoxDecoration(
                border: Border(left: BorderSide(color: Brand.gold, width: 5)),
              ),
              child: Text(
                title,
                style: const TextStyle(
                  fontSize: 24,
                  height: 1.2,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),
            if (text != null)
              Padding(
                padding: const EdgeInsets.only(left: 17, top: 6),
                child: Text(text, style: const TextStyle(color: Brand.muted)),
              ),
            const SizedBox(height: 18),
            Rise(child: child),
          ],
        ),
      ),
    );
  }
}

class _Start extends StatelessWidget {
  const _Start();

  @override
  Widget build(BuildContext context) {
    return const Column(
      children: [
        LogoCard(height: 120),
        SizedBox(height: 22),
        Panel(
          child: Column(
            children: [
              Text(
                'Reem Osama Said',
                style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
              ),
              SizedBox(height: 4),
              Text(
                'AI & ML internship at Violet Programming Company\n'
                '12 November – 15 December 2026',
                textAlign: TextAlign.center,
                style: TextStyle(color: Brand.muted),
              ),
            ],
          ),
        ),
      ],
    );
  }
}

class _Journey extends StatefulWidget {
  const _Journey();

  @override
  State<_Journey> createState() => _JourneyState();
}

class _JourneyState extends State<_Journey> {
  int _week = 0;

  @override
  Widget build(BuildContext context) {
    final week = weeks[_week];
    return Column(
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            for (var i = 0; i < weeks.length; i++)
              Semantics(
                button: true,
                selected: i == _week,
                label: weeks[i].title,
                excludeSemantics: true,
                child: InkWell(
                  customBorder: const CircleBorder(),
                  onTap: () => setState(() => _week = i),
                  child: AnimatedContainer(
                    duration: motion(context, 300),
                    width: 50,
                    height: 50,
                    alignment: Alignment.center,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: i == _week ? Brand.gold : Brand.navy,
                      border: Border.all(
                        color: i <= _week ? Brand.gold : Brand.line,
                        width: 3,
                      ),
                    ),
                    child: Text(
                      '${i + 1}',
                      style: TextStyle(
                        fontWeight: FontWeight.bold,
                        color: i == _week ? Brand.navyDark : Brand.ink,
                      ),
                    ),
                  ),
                ),
              ),
          ],
        ),
        const SizedBox(height: 18),
        Rise(
          key: ValueKey(_week),
          child: Panel(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  week.title,
                  style: const TextStyle(
                    fontSize: 20,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                Text(week.dates, style: const TextStyle(color: Brand.muted)),
                const SizedBox(height: 12),
                Text(week.text),
                const SizedBox(height: 12),
                Text(
                  week.result,
                  style: const TextStyle(
                    color: Brand.goldLight,
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }
}

class _Data extends StatefulWidget {
  const _Data();

  @override
  State<_Data> createState() => _DataState();
}

class _DataState extends State<_Data> {
  int _selected = 0;

  @override
  Widget build(BuildContext context) {
    final data = datasets[_selected];
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Rise(
          key: ValueKey(_selected),
          child: Panel(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(data.row, style: const TextStyle(fontSize: 17)),
                const SizedBox(height: 10),
                CategoryPill(data.category),
              ],
            ),
          ),
        ),
        const SizedBox(height: 10),
        for (var i = 0; i < datasets.length; i++)
          InkWell(
            borderRadius: BorderRadius.circular(8),
            onTap: () => setState(() => _selected = i),
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
              decoration: BoxDecoration(
                color: i == _selected ? Brand.navyLight : null,
                borderRadius: BorderRadius.circular(8),
              ),
              child: GrowingBar(
                name: datasets[i].name,
                value: datasets[i].bar,
                label: datasets[i].records,
                color: datasets[i].color,
              ),
            ),
          ),
        const SizedBox(height: 8),
        const Wrap(
          spacing: 14,
          runSpacing: 4,
          children: [
            _Key(Brand.blue, 'English'),
            _Key(Brand.green, 'Arabic'),
            _Key(Brand.purple, 'Both in one sentence'),
            _Key(Brand.gold, 'All three kinds'),
          ],
        ),
      ],
    );
  }
}

class _Key extends StatelessWidget {
  const _Key(this.color, this.label);

  final Color color;
  final String label;

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Container(width: 12, height: 12, color: color),
        const SizedBox(width: 6),
        Flexible(
          child: Text(label, style: const TextStyle(color: Brand.muted)),
        ),
      ],
    );
  }
}

class _Models extends StatelessWidget {
  const _Models();

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        for (final (name, accuracy) in models)
          GrowingBar(
            name: name,
            value: accuracy / 100,
            label: '$accuracy%',
            color: name == 'Logistic Regression' ? Brand.gold : Brand.blue,
          ),
      ],
    );
  }
}

/// The turning point: the same models, before and after an honest test.
class _Truth extends StatefulWidget {
  const _Truth();

  @override
  State<_Truth> createState() => _TruthState();
}

class _TruthState extends State<_Truth> {
  bool _handwritten = false;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final g in generations)
          GrowingBar(
            name: g.name,
            value: (_handwritten ? g.handwritten : g.generated) / 100,
            label: '${_handwritten ? g.handwritten : g.generated}%',
            color: g.name == 'Final model' ? Brand.gold : Brand.blue,
          ),
        const SizedBox(height: 14),
        FilledButton(
          onPressed: () => setState(() => _handwritten = !_handwritten),
          child: Text(
            _handwritten
                ? 'Back to the generated tests'
                : 'Test on 199 new sentences',
          ),
        ),
        const SizedBox(height: 14),
        Text(
          _handwritten
              ? 'The best English model fell to 27.6%. It knew shop names, not '
                    'the way people talk. More varied data closed most of the gap.'
              : 'On their own generated tests, almost every model looks '
                    'finished. Is it true?',
          style: const TextStyle(fontSize: 17, height: 1.4),
        ),
      ],
    );
  }
}

class _Confidence extends StatefulWidget {
  const _Confidence();

  @override
  State<_Confidence> createState() => _ConfidenceState();
}

class _ConfidenceState extends State<_Confidence> {
  static const _sentences = 199;
  static const _mistakes = 10;

  int _index = confidence.indexWhere((c) => c.$1 == 70);

  @override
  Widget build(BuildContext context) {
    final (limit, kept, right) = confidence[_index];
    final wrong = kept - right;
    final caught = _mistakes - wrong;
    final parts = [
      (Brand.green, right, 'answered, right'),
      (Brand.red, wrong, 'answered, wrong'),
      (Brand.gold, caught, 'mistakes stopped in time'),
      (
        const Color(0xFF5A6D96),
        _sentences - kept - caught,
        'right, but checked anyway',
      ),
    ];
    return Panel(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('At least $limit% sure', style: const TextStyle(fontSize: 20)),
          Slider(
            value: _index.toDouble(),
            max: confidence.length - 1,
            divisions: confidence.length - 1,
            label: '$limit%',
            semanticFormatterCallback: (_) => '$limit%',
            onChanged: (value) => setState(() => _index = value.round()),
          ),
          ClipRRect(
            borderRadius: BorderRadius.circular(6),
            child: SizedBox(
              height: 34,
              child: Row(
                children: [
                  for (final (color, count, _) in parts)
                    Expanded(
                      flex: count,
                      child: ColoredBox(color: color),
                    ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 14),
          for (final (color, count, label) in parts)
            Padding(
              padding: const EdgeInsets.symmetric(vertical: 2),
              child: _Key(color, '$count $label'),
            ),
          const SizedBox(height: 12),
          Text(
            limit == 70
                ? 'I chose 70%. The model answers 4 of 5 sentences alone and is '
                      'right 99% of the time.'
                : limit < 70
                ? 'It asks for help less often, but more mistakes pass.'
                : 'A few more mistakes are stopped, but it asks for help '
                      'much more often.',
          ),
        ],
      ),
    );
  }
}

class _Lessons extends StatelessWidget {
  const _Lessons();

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        for (final (title, text) in lessons)
          Padding(
            padding: const EdgeInsets.only(bottom: 12),
            child: Panel(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    style: const TextStyle(
                      fontSize: 17,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 6),
                  Text(text, style: const TextStyle(color: Brand.muted)),
                ],
              ),
            ),
          ),
      ],
    );
  }
}

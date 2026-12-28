import 'package:flutter/material.dart';

import 'app_theme.dart';
import 'budget.dart';
import 'money.dart';

/// Length of an animation, or zero when the phone asks for less motion.
Duration motion(BuildContext context, int milliseconds) =>
    MediaQuery.of(context).disableAnimations
        ? Duration.zero
        : Duration(milliseconds: milliseconds);

/// The first letter decides, like dir="auto" on the dashboard.
TextDirection directionOf(String text) {
  final letter = RegExp(r'\p{L}', unicode: true).firstMatch(text)?[0];
  return letter != null && RegExp(r'[\u0590-\u08FF]').hasMatch(letter)
      ? TextDirection.rtl
      : TextDirection.ltr;
}

/// The VioletPro logo on white, as in the presentation.
class LogoCard extends StatelessWidget {
  const LogoCard({super.key, this.height = 44});

  final double height;

  @override
  Widget build(BuildContext context) {
    return Container(
      height: height,
      padding: EdgeInsets.symmetric(
        horizontal: height * 0.16,
        vertical: height * 0.08,
      ),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(height * 0.16),
        border: Border.all(color: Brand.line),
      ),
      child: Image.asset(
        'assets/logo.png',
        semanticLabel: 'VioletPro, Designed To Last',
      ),
    );
  }
}

/// The edges of a screen. Its last lines can scroll above the bottom bar.
EdgeInsets screenPadding(BuildContext context) =>
    EdgeInsets.fromLTRB(18, 18, 18, 18 + MediaQuery.paddingOf(context).bottom);

/// A large rounded card: white, or navy or gold for the main thing on a screen.
class Panel extends StatelessWidget {
  const Panel({super.key, required this.child, this.color = Brand.card});

  final Widget child;
  final Color color;

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: double.infinity,
      child: Material(
        color: color,
        borderRadius: BorderRadius.circular(Brand.cardRadius),
        clipBehavior: Clip.antiAlias,
        child: Padding(padding: const EdgeInsets.all(20), child: child),
      ),
    );
  }
}

/// A pill whose edge fills up from the top, clockwise, to `value` (0 to 1).
class RingPill extends StatelessWidget {
  const RingPill({
    super.key,
    required this.value,
    required this.label,
    required this.child,
    this.fill,
    this.color = Brand.navy,
    this.track = Brand.track,
  });

  final double value;

  /// What the edge measures, for a screen reader.
  final String label;
  final Widget child;
  final Color? fill;
  final Color color;
  final Color track;

  @override
  Widget build(BuildContext context) {
    final end = value.clamp(0.0, 1.0);
    return Semantics(
      container: true,
      label: label,
      value: '${(end * 100).round()}%',
      child: TweenAnimationBuilder<double>(
        tween: Tween(begin: 0, end: end),
        duration: motion(context, 900),
        curve: Curves.easeOutCubic,
        builder: (_, t, child) => CustomPaint(
          painter: _RingPainter(t, fill, color, track),
          child: child,
        ),
        child: ConstrainedBox(
          constraints: const BoxConstraints(minHeight: 96),
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 36, vertical: 20),
            child: Center(heightFactor: 1, child: child),
          ),
        ),
      ),
    );
  }
}

class _RingPainter extends CustomPainter {
  const _RingPainter(this.value, this.fill, this.color, this.track);

  static const _width = 12.0;

  final double value;
  final Color? fill;
  final Color color;
  final Color track;

  @override
  void paint(Canvas canvas, Size size) {
    final box = (Offset.zero & size).deflate(_width / 2);
    final r = Radius.circular(box.shortestSide / 2);
    final path = Path()
      ..moveTo(box.center.dx, box.top)
      ..lineTo(box.right - r.x, box.top)
      ..arcToPoint(Offset(box.right, box.top + r.y), radius: r)
      ..lineTo(box.right, box.bottom - r.y)
      ..arcToPoint(Offset(box.right - r.x, box.bottom), radius: r)
      ..lineTo(box.left + r.x, box.bottom)
      ..arcToPoint(Offset(box.left, box.bottom - r.y), radius: r)
      ..lineTo(box.left, box.top + r.y)
      ..arcToPoint(Offset(box.left + r.x, box.top), radius: r)
      ..close();
    if (fill != null) canvas.drawPath(path, Paint()..color = fill!);
    final pen = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = _width
      ..strokeCap = StrokeCap.round;
    canvas.drawPath(path, pen..color = track);
    if (value <= 0) return;
    final line = path.computeMetrics().first;
    canvas.drawPath(
      line.extractPath(0, line.length * value),
      pen..color = color,
    );
    // The point it has reached
    canvas.drawCircle(
      line.getTangentForOffset(line.length * value)!.position,
      3,
      Paint()..color = track,
    );
  }

  @override
  bool shouldRepaint(_RingPainter old) =>
      old.value != value ||
      old.fill != fill ||
      old.color != color ||
      old.track != track;
}

/// The amount and its currency. The form around it shows a mistyped amount.
class AmountRow extends StatelessWidget {
  const AmountRow({
    super.key,
    required this.controller,
    required this.currency,
    required this.onCurrency,
    this.enabled = true,
    this.hint,
  });

  final TextEditingController controller;
  final String currency;
  final ValueChanged<String> onCurrency;
  final bool enabled;
  final String? hint;

  @override
  Widget build(BuildContext context) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Expanded(
          child: TextFormField(
            controller: controller,
            enabled: enabled,
            keyboardType: const TextInputType.numberWithOptions(decimal: true),
            decoration: InputDecoration(labelText: 'Amount', hintText: hint),
            validator: amountError,
            autovalidateMode: AutovalidateMode.onUnfocus,
          ),
        ),
        const SizedBox(width: 10),
        DropdownButton<String>(
          value: currency,
          onChanged: enabled ? (value) => onCurrency(value!) : null,
          items: [
            for (final c in currencies)
              DropdownMenuItem(value: c, child: Text(c)),
          ],
        ),
      ],
    );
  }
}

class CategoryPill extends StatelessWidget {
  const CategoryPill(this.category, {super.key, this.fontSize = 12});

  final String category;
  final double fontSize;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: EdgeInsets.symmetric(
        horizontal: fontSize * 0.9,
        vertical: fontSize * 0.35,
      ),
      decoration: BoxDecoration(
        color: Brand.categoryColor(category),
        borderRadius: BorderRadius.circular(99),
      ),
      child: Text(
        category,
        style: TextStyle(
          color: Brand.navy,
          fontSize: fontSize,
          fontWeight: FontWeight.bold,
        ),
      ),
    );
  }
}

/// A horizontal bar that grows to `value` (0 to 1).
class GrowingBar extends StatelessWidget {
  const GrowingBar({
    super.key,
    required this.name,
    required this.value,
    required this.label,
    this.color = Brand.navy,
  });

  final String name;
  final double value;
  final String label;
  final Color color;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 5),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(
            width: double.infinity,
            child: Wrap(
              alignment: WrapAlignment.spaceBetween,
              spacing: 8,
              children: [
                Text(name),
                Text(
                  label,
                  style: const TextStyle(fontWeight: FontWeight.w600),
                ),
              ],
            ),
          ),
          const SizedBox(height: 4),
          ClipRRect(
            borderRadius: BorderRadius.circular(99),
            child: TweenAnimationBuilder<double>(
              tween: Tween(begin: 0, end: value),
              duration: motion(context, 900),
              curve: Curves.easeOutCubic,
              builder: (_, width, __) => LinearProgressIndicator(
                value: width,
                minHeight: 10,
                color: color,
                backgroundColor: Brand.track,
              ),
            ),
          ),
        ],
      ),
    );
  }
}

/// Shows its child with the soft upward motion of the presentation.
class Rise extends StatelessWidget {
  const Rise({super.key, required this.child});

  final Widget child;

  @override
  Widget build(BuildContext context) {
    return TweenAnimationBuilder<double>(
      tween: Tween(begin: 0, end: 1),
      duration: motion(context, 500),
      curve: Curves.easeOutCubic,
      builder: (_, t, child) => Opacity(
        opacity: t,
        child: Transform.translate(
          offset: Offset(0, 16 * (1 - t)),
          child: child,
        ),
      ),
      child: child,
    );
  }
}

/// One budget line: a warning in gold or red, or "on track" in green.
/// [onNavy] is for a navy card.
class BudgetNote extends StatelessWidget {
  const BudgetNote(this.status, {super.key, this.onNavy = false});

  final bool onNavy;
  final BudgetStatus status;

  @override
  Widget build(BuildContext context) {
    final (icon, color) = switch (status.state) {
      BudgetState.over => (
          Icons.error_outline,
          onNavy ? Brand.onNavyRed : Brand.redText
        ),
      BudgetState.soon => (
          Icons.warning_amber_rounded,
          onNavy ? Brand.gold : Brand.goldText
        ),
      BudgetState.onTrack => (
          Icons.check_circle_outline,
          onNavy ? Brand.onNavyGreen : Brand.greenText
        ),
    };
    return Padding(
      padding: const EdgeInsets.only(top: 8),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(icon, color: color, size: 20),
          const SizedBox(width: 8),
          Expanded(
            child: Text(
              budgetMessage(status, DateTime.now()),
              style: TextStyle(color: color, height: 1.4),
            ),
          ),
        ],
      ),
    );
  }
}

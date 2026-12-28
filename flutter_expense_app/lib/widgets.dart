import 'package:flutter/material.dart';

import 'app_theme.dart';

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
        border: Border.all(color: Brand.gold, width: 2),
      ),
      child: Image.asset(
        'assets/logo.png',
        semanticLabel: 'VioletPro, Designed To Last',
      ),
    );
  }
}

/// A card with a gold line on top.
class Panel extends StatelessWidget {
  const Panel({super.key, required this.child});

  final Widget child;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      decoration: BoxDecoration(
        color: Brand.card,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: Brand.line),
      ),
      clipBehavior: Clip.antiAlias,
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Container(height: 3, color: Brand.gold),
          Padding(padding: const EdgeInsets.all(16), child: child),
        ],
      ),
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
          color: Brand.navyDark,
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
    this.color = Brand.blue,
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
          Row(
            children: [
              Expanded(child: Text(name)),
              Text(
                label,
                style: const TextStyle(
                  color: Brand.goldLight,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ],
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
                backgroundColor: Brand.deep,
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

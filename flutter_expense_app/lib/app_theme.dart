import 'package:flutter/material.dart';

/// Colours of the project presentation: navy and gold.
class Brand {
  static const navyDark = Color(0xFF0F2142);
  static const navy = Color(0xFF152B52);
  static const navyLight = Color(0xFF243F73);
  static const deep = Color(0xFF0A1630);
  static const card = Color(0xFF16294D);
  static const line = Color(0xFF2C3F66);
  static const gold = Color(0xFFE8B923);
  static const goldLight = Color(0xFFFAE162);
  static const ink = Color(0xFFEEF2FB);
  static const muted = Color(0xFFA9B6D3);
  static const blue = Color(0xFF5B82C6);
  static const green = Color(0xFF10B981);
  static const purple = Color(0xFFC084FC);
  static const red = Color(0xFFEF4444);

  static const background = LinearGradient(
    colors: [navyDark, navy, Color(0xFF1D3A6B)],
    stops: [0, 0.7, 1],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );

  static const _categories = {
    'Charity & Donations': (Color(0xFFFAE162), Icons.favorite),
    'Entertainment & Recreation': (Color(0xFFF9A8D4), Icons.movie),
    'Financial Services': (Color(0xFF5EEAD4), Icons.account_balance),
    'Food & Dining': (Color(0xFFFDBA74), Icons.restaurant),
    'Government & Legal': (Color(0xFFD6C7B8), Icons.gavel),
    'Healthcare & Medical': (Color(0xFFFCA5A5), Icons.local_hospital),
    'Income': (Color(0xFF86EFAC), Icons.payments),
    'Shopping & Retail': (Color(0xFFD8B4FE), Icons.shopping_bag),
    'Transportation': (Color(0xFF93C5FD), Icons.directions_car),
    'Utilities & Services': (Color(0xFFBEF264), Icons.build),
  };

  static Color categoryColor(String name) => _categories[name]?.$1 ?? muted;
  static IconData categoryIcon(String name) =>
      _categories[name]?.$2 ?? Icons.category;

  static ThemeData theme() {
    const scheme = ColorScheme.dark(
      primary: gold,
      onPrimary: navyDark,
      secondary: goldLight,
      onSecondary: navyDark,
      surface: navyDark,
      onSurface: ink,
      error: red,
    );
    return ThemeData(
      useMaterial3: true,
      // Without it, the web app shows boxes until an Arabic font is downloaded.
      fontFamilyFallback: const ['DejaVuSansArabic'],
      colorScheme: scheme,
      scaffoldBackgroundColor: navyDark,
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          disabledBackgroundColor: line,
          disabledForegroundColor: muted,
          minimumSize: const Size(64, 48),
          textStyle: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: deep,
        hintStyle: const TextStyle(color: Color(0xFF8495BB)),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: const BorderSide(color: line, width: 2),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: const BorderSide(color: gold, width: 2),
        ),
      ),
    );
  }
}

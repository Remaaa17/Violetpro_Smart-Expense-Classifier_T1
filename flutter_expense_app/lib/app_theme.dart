import 'package:flutter/material.dart';

/// Navy and gold, as in the project presentation, on a light grey page with
/// large rounded cards.
class Brand {
  // Surfaces
  static const page = Color(0xFFE9EDF2);
  static const card = Colors.white;
  static const field = Color(0xFFF5F7FA);
  static const navy = Color(0xFF0F2142);
  static const navyLight =
      Color(0xFF2B4577); // the empty part of a ring on navy
  static const gold = Color(0xFFE8B923);

  // Letters on the page and on cards
  static const ink = navy;
  static const muted = Color(0xFF56627D);
  static const goldText = Color(0xFF7A5900);
  static const greenText = Color(0xFF0A6B4A);
  static const redText = Color(0xFFB3261E);

  // Letters and marks on navy
  static const onNavyMuted = Color(0xFFB9C4DB);
  static const onNavyRed = Color(0xFFFCA5A5);
  static const onNavyGreen = Color(0xFF6EE7B7);

  // Lines and marks
  static const line = Color(0xFFD5DCE6);
  static const edge = Color(0xFF6F7B95); // fields and round buttons
  static const track = Color(0xFFDDE3EC);
  static const navySoft = Color(0xFF5B78B0);

  // Roundness and headings
  static const cardRadius = 32.0;
  static const heading = TextStyle(
    fontSize: 30,
    height: 1.2,
    letterSpacing: -0.6,
    fontWeight: FontWeight.w600,
  );
  static const section = TextStyle(
    fontSize: 20,
    letterSpacing: -0.2,
    fontWeight: FontWeight.w600,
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

  static Color categoryColor(String name) => _categories[name]?.$1 ?? track;
  static IconData categoryIcon(String name) =>
      _categories[name]?.$2 ?? Icons.category;

  static ThemeData theme() {
    OutlineInputBorder border(Color color, [double width = 1.5]) =>
        OutlineInputBorder(
          borderRadius: BorderRadius.circular(24),
          borderSide: BorderSide(color: color, width: width),
        );
    const button = TextStyle(fontSize: 16, fontWeight: FontWeight.w600);
    return ThemeData(
      useMaterial3: true,
      // Without it, the web app shows boxes until an Arabic font is downloaded.
      fontFamilyFallback: const ['DejaVuSansArabic'],
      colorScheme: const ColorScheme.light(
        primary: navy,
        onPrimary: Colors.white,
        secondary: gold,
        onSecondary: navy,
        surface: card,
        onSurface: ink,
        onSurfaceVariant: muted,
        outline: edge,
        outlineVariant: line,
        error: redText,
      ),
      scaffoldBackgroundColor: page,
      appBarTheme: const AppBarTheme(
        backgroundColor: page,
        surfaceTintColor: Colors.transparent,
      ),
      dialogTheme: DialogThemeData(
        backgroundColor: card,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(cardRadius),
        ),
      ),
      bottomSheetTheme: const BottomSheetThemeData(
        backgroundColor: card,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.vertical(top: Radius.circular(cardRadius)),
        ),
      ),
      snackBarTheme: SnackBarThemeData(
        behavior: SnackBarBehavior.floating,
        backgroundColor: navy,
        actionTextColor: gold,
        contentTextStyle: const TextStyle(
          color: Colors.white,
          fontFamilyFallback: ['DejaVuSansArabic'],
        ),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(24)),
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          disabledBackgroundColor: track,
          disabledForegroundColor: muted,
          minimumSize: const Size(64, 52),
          shape: const StadiumBorder(),
          textStyle: button,
        ),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(
          foregroundColor: ink,
          minimumSize: const Size(64, 48),
          side: const BorderSide(color: navy, width: 1.5),
          shape: const StadiumBorder(),
        ),
      ),
      chipTheme: const ChipThemeData(
        backgroundColor: card,
        labelStyle: TextStyle(
          color: ink,
          fontFamilyFallback: ['DejaVuSansArabic'],
        ),
        side: BorderSide(color: line),
        shape: StadiumBorder(),
        padding: EdgeInsets.symmetric(horizontal: 8, vertical: 8),
      ),
      switchTheme: SwitchThemeData(
        thumbColor: WidgetStateProperty.resolveWith(
            (states) => states.contains(WidgetState.selected) ? gold : edge),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: field,
        contentPadding:
            const EdgeInsets.symmetric(horizontal: 20, vertical: 18),
        labelStyle: const TextStyle(color: muted),
        hintStyle: const TextStyle(color: muted),
        enabledBorder: border(edge),
        disabledBorder: border(line),
        focusedBorder: border(navy, 2.5),
        errorBorder: border(redText),
        focusedErrorBorder: border(redText, 2.5),
        errorMaxLines: 2,
      ),
    );
  }
}

import 'package:expense_classifier_app/money.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  test('reads the amount and its currency', () {
    expect(findAmount('دفعت 200 جنيه'), const Money(200, 'EGP'));
    expect(findAmount('دفعت مية جنيه في ستاربكس'), const Money(100, 'EGP'));
    expect(findAmount('فطرت في كوستا ب475 درهم'), const Money(475, 'AED'));
    expect(
        findAmount('picked up a shirt for 41 dollars'), const Money(41, 'USD'));
    expect(findAmount('دفعت ٣٥٠ جنيه'), const Money(350, 'EGP'));
    expect(findAmount('جبت موبايل ب 15 الف'), const Money(15000, 'EGP'));
    expect(findAmount('paid 200'), const Money(200, 'EGP'));
    expect(findAmount('uber home'), isNull);
  });

  test('writes amounts with commas', () {
    expect(formatAmount(1250), '1,250');
    expect(formatAmount(5.5), '5.50');
  });

  test('reads a typed amount, or says what is wrong', () {
    expect(readAmount('150'), 150);
    expect(readAmount(' 1,250.50 '), 1250.5);
    expect(readAmount('٣٥٠'), 350); // an Arabic keyboard
    for (final wrong in ['12o', '12,5', '-5', '0', '1.2.3']) {
      expect(readAmount(wrong), isNull, reason: wrong);
      expect(amountError(wrong), isNotNull, reason: wrong);
    }
    expect(amountError('150'), isNull);
    expect(amountError(''), isNull); // the amount is optional
  });
}

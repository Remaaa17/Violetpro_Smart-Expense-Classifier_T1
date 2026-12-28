import 'package:flutter/material.dart';

import '../app_theme.dart';
import '../expense_store.dart';
import '../money.dart';
import '../widgets.dart';
import 'history_screen.dart';

/// Changes a saved expense. Closes with true when the user wants to delete it.
class EditExpenseScreen extends StatefulWidget {
  const EditExpenseScreen({
    super.key,
    required this.expense,
    required this.store,
    required this.categories,
  });

  final Expense expense;
  final ExpenseStore store;
  final List<String> categories;

  @override
  State<EditExpenseScreen> createState() => _EditExpenseScreenState();
}

class _EditExpenseScreenState extends State<EditExpenseScreen> {
  final _form = GlobalKey<FormState>();
  late final _text = TextEditingController(text: widget.expense.text);
  late final _amount =
      TextEditingController(text: amountForField(widget.expense.amount));
  late String _currency = widget.expense.currency;
  late String _category = widget.expense.category;
  late DateTime _date = widget.expense.date;

  @override
  void dispose() {
    _text.dispose();
    _amount.dispose();
    super.dispose();
  }

  Future<void> _pickDate() async {
    final now = DateTime.now();
    final day = await showDatePicker(
      context: context,
      initialDate: _date,
      firstDate: DateTime(2000),
      lastDate: _date.isAfter(now) ? _date : now,
    );
    if (day == null || !mounted) return;
    setState(() => _date =
        DateTime(day.year, day.month, day.day, _date.hour, _date.minute));
  }

  void _save() {
    if (!_form.currentState!.validate()) return;
    widget.store.update(
      widget.expense,
      text: _text.text.trim(),
      category: _category,
      amount: readAmount(_amount.text),
      currency: _currency,
      date: _date,
    );
    Navigator.pop(context);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Edit expense'),
        centerTitle: false,
        leadingWidth: 74,
        leading: Center(
          child: BackButton(
            style: IconButton.styleFrom(
              fixedSize: const Size(48, 48),
              side: const BorderSide(color: Brand.navy, width: 2),
            ),
          ),
        ),
      ),
      body: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 600),
            child: Form(
              key: _form,
              child: ListView(
                padding: const EdgeInsets.all(18),
                children: [
                  Panel(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        TextFormField(
                          controller: _text,
                          maxLength: 500,
                          minLines: 1,
                          maxLines: 3,
                          textDirection: directionOf(_text.text),
                          decoration: const InputDecoration(
                            labelText: 'Description',
                            counterText: '',
                          ),
                          validator: (text) => (text ?? '').trim().isEmpty
                              ? 'Write what you paid for.'
                              : null,
                        ),
                        const SizedBox(height: 16),
                        AmountRow(
                          controller: _amount,
                          currency: _currency,
                          onCurrency: (c) => setState(() => _currency = c),
                        ),
                        const SizedBox(height: 16),
                        DropdownButtonFormField<String>(
                          initialValue: _category,
                          isExpanded: true,
                          decoration:
                              const InputDecoration(labelText: 'Category'),
                          onChanged: (value) =>
                              setState(() => _category = value!),
                          items: [
                            for (final c in widget.categories)
                              DropdownMenuItem(value: c, child: Text(c)),
                          ],
                        ),
                        if (_category != widget.expense.category)
                          const Padding(
                            padding: EdgeInsets.only(top: 8),
                            child: Text(
                              'The app will use this category the next time you '
                              'write this.',
                              style: TextStyle(color: Brand.goldText),
                            ),
                          ),
                        const SizedBox(height: 8),
                        ListTile(
                          contentPadding: EdgeInsets.zero,
                          leading: const Icon(Icons.event),
                          title: const Text('Date'),
                          subtitle: Text(dayName(_date)),
                          trailing: const Icon(Icons.chevron_right),
                          onTap: _pickDate,
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 16),
                  FilledButton(
                    onPressed: _save,
                    child: const Text('Save changes'),
                  ),
                  const SizedBox(height: 12),
                  TextButton.icon(
                    onPressed: () => Navigator.pop(context, true),
                    style: TextButton.styleFrom(
                      foregroundColor: Brand.redText,
                      minimumSize: const Size(64, 48),
                    ),
                    icon: const Icon(Icons.delete_outline),
                    label: const Text('Delete expense'),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

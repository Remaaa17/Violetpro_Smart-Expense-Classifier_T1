import 'package:flutter/material.dart';
import 'package:speech_to_text/speech_to_text.dart';

import 'app_theme.dart';

/// Microphone and language. The phone listens for one language at a time.
class VoiceButton extends StatefulWidget {
  const VoiceButton({super.key, required this.onHeard, required this.onStatus});

  /// The finished sentence.
  final ValueChanged<String> onHeard;

  /// A line to show the user, or null to clear it.
  final ValueChanged<String?> onStatus;

  @override
  State<VoiceButton> createState() => _VoiceButtonState();
}

class _VoiceButtonState extends State<VoiceButton> {
  final _speech = SpeechToText();
  bool _ready = false;
  bool _listening = false;
  bool _arabic = true;

  @override
  void dispose() {
    if (_ready) _speech.cancel();
    super.dispose();
  }

  void _stopped([String? problem]) {
    if (!mounted) return;
    setState(() => _listening = false);
    widget.onStatus(problem);
  }

  Future<void> _toggle() async {
    if (_listening) {
      await _speech.stop(); // the last words still arrive in onResult
      return;
    }
    const noVoice =
        'Voice is not available. Allow the microphone, or use the one on your '
        'keyboard.';
    try {
      _ready = _ready ||
          await _speech.initialize(
            onError: (error) => _stopped(switch (error.errorMsg) {
              'error_no_match' ||
              'error_speech_timeout' ||
              'no-speech' =>
                'Nothing was heard. Try again.',
              'error_network' ||
              'network' =>
                'Voice needs an internet connection.',
              _ => noVoice,
            }),
            onStatus: (status) {
              if (status != SpeechToText.listeningStatus && _listening) {
                _stopped();
              }
            },
          );
      if (!_ready) return _stopped(noVoice);
      if (!mounted) return;
      setState(() => _listening = true);
      widget.onStatus('Listening...');
      await _speech.listen(
        listenOptions: SpeechListenOptions(
          localeId: _arabic ? 'ar-EG' : 'en-US',
          cancelOnError: true,
          pauseFor: const Duration(seconds: 3),
        ),
        onResult: (result) {
          if (!mounted) return;
          if (!result.finalResult) {
            widget.onStatus('Listening: ${result.recognizedWords}');
          } else if (result.recognizedWords.trim().isNotEmpty) {
            _stopped();
            widget.onHeard(result.recognizedWords);
          }
        },
      );
    } catch (_) {
      _stopped(noVoice); // this device has no speech recognition
    }
  }

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        IconButton.filled(
          tooltip: _listening ? 'Stop' : 'Speak',
          iconSize: 24,
          style: IconButton.styleFrom(
            minimumSize: const Size(52, 52),
            backgroundColor: _listening ? Brand.redText : Brand.card,
            foregroundColor: _listening ? Colors.white : Brand.navy,
            side: BorderSide(
              width: 2,
              color: _listening ? Brand.redText : Brand.navy,
            ),
          ),
          icon: Icon(_listening ? Icons.stop : Icons.mic),
          onPressed: _toggle,
        ),
        TextButton(
          onPressed:
              _listening ? null : () => setState(() => _arabic = !_arabic),
          style: TextButton.styleFrom(minimumSize: const Size(48, 48)),
          child: Text(
            _arabic ? 'عربي' : 'EN',
            semanticsLabel:
                'Voice language: ${_arabic ? 'Arabic' : 'English'}. Tap to '
                'switch',
          ),
        ),
      ],
    );
  }
}

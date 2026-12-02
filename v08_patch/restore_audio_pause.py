from pathlib import Path

p = Path("source/fatiha_android/lib/screens/dua_amal_screen.dart")
s = p.read_text()

# Add explicit pause/resume state while preserving the existing stop-on-replay behavior.
if "bool _audioPaused = false;" not in s:
    s = s.replace("  int? _playingId;\n", "  int? _playingId;\n  bool _audioPaused = false;\n", 1)

if "Future<void> _togglePause()" not in s:
    anchor = "  void _message(String value) {"
    method = """  Future<void> _togglePause() async {
    try {
      if (_audioPaused) {
        await _player.resume();
        if (mounted) setState(() => _audioPaused = false);
      } else {
        await _player.pause();
        if (mounted) setState(() => _audioPaused = true);
      }
    } catch (_) {
      _message('অডিও বিরতি বা পুনরায় চালু করা যায়নি।');
    }
  }

"""
    assert anchor in s, "Audio helper insertion point missing"
    s = s.replace(anchor, method + anchor, 1)

s = s.replace("if (mounted) setState(() => _playingId = null);", "if (mounted) setState(() { _playingId = null; _audioPaused = false; });", 1)
s = s.replace("if (mounted) setState(() => _playingId = null);", "if (mounted) setState(() { _playingId = null; _audioPaused = false; });", 1)
s = s.replace("if (mounted) setState(() => _playingId = item.id);", "if (mounted) setState(() { _playingId = item.id; _audioPaused = false; });", 1)

old = """    if (item.audioUrl.isNotEmpty || item.audioLocalPath.isNotEmpty) Align(alignment: Alignment.centerLeft, child: TextButton.icon(
      onPressed: () => _play(item), icon: Icon(_playingId == item.id ? Icons.graphic_eq : Icons.play_arrow), label: Text(_playingId == item.id ? 'অডিও চলছে' : 'অডিও শুনুন'))),"""
new = """    if (item.audioUrl.isNotEmpty || item.audioLocalPath.isNotEmpty) Wrap(
      spacing: 8,
      crossAxisAlignment: WrapCrossAlignment.center,
      children: [
        TextButton.icon(
          onPressed: () => _play(item),
          icon: Icon(_playingId == item.id ? Icons.stop_circle_outlined : Icons.play_arrow),
          label: Text(_playingId == item.id ? 'বন্ধ করুন' : 'অডিও শুনুন'),
        ),
        if (_playingId == item.id) OutlinedButton.icon(
          onPressed: _togglePause,
          icon: Icon(_audioPaused ? Icons.play_arrow : Icons.pause),
          label: Text(_audioPaused ? 'চালু করুন' : 'Pause'),
        ),
      ],
    ),"""
assert old in s, "Existing audio action widget not found; refusing to patch."
s = s.replace(old, new, 1)
p.write_text(s)
print("Added explicit Pause/Resume control; Play/Stop behavior retained.")

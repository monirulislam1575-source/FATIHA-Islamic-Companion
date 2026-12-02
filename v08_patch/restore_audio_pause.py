from pathlib import Path

p = Path("source/fatiha_android/lib/screens/dua_amal_screen.dart")
s = p.read_text(encoding="utf-8")

# Add explicit playback state.
if "bool _audioPaused = false;" not in s:
    s = s.replace("  int? _playingId;\n", "  int? _playingId;\n  bool _audioPaused = false;\n", 1)

# Keep the playback status synchronized when a track finishes.
s = s.replace(
    "if (mounted) setState(() => _playingId = null);",
    "if (mounted) setState(() { _playingId = null; _audioPaused = false; });",
    1,
)

# Replace the old toggle-play behavior with a dedicated Play action.
start = s.index("  Future<void> _play(IslamicContent item) async {")
end = s.index("\n  void _message(String value)", start)
play_methods = """  Future<void> _play(IslamicContent item) async {
    try {
      await _player.stop();
      if (item.audioLocalPath.isNotEmpty && await File(item.audioLocalPath).exists()) {
        await _player.play(DeviceFileSource(item.audioLocalPath));
      } else if (item.audioUrl.isNotEmpty) {
        await _player.play(UrlSource(item.audioUrl));
      } else {
        _message('এই কন্টেন্টের জন্য এখনো অডিও যোগ করা হয়নি।');
        return;
      }
      if (mounted) setState(() { _playingId = item.id; _audioPaused = false; });
    } catch (_) {
      if (mounted) setState(() { _playingId = null; _audioPaused = false; });
      _message('অডিও চালানো যায়নি। ফাইল বা ইন্টারনেট সংযোগ পরীক্ষা করুন।');
    }
  }

  Future<void> _pauseResume() async {
    if (_playingId == null) return;
    try {
      if (_audioPaused) {
        await _player.resume();
      } else {
        await _player.pause();
      }
      if (mounted) setState(() => _audioPaused = !_audioPaused);
    } catch (_) {
      _message('অডিও Pause/Resume করা যায়নি।');
    }
  }

  Future<void> _stopAudio() async {
    try {
      await _player.stop();
      if (mounted) setState(() { _playingId = null; _audioPaused = false; });
    } catch (_) {
      _message('অডিও বন্ধ করা যায়নি।');
    }
  }
"""
s = s[:start] + play_methods + s[end:]

old = """    if (item.audioUrl.isNotEmpty || item.audioLocalPath.isNotEmpty) Align(alignment: Alignment.centerLeft, child: TextButton.icon(
      onPressed: () => _play(item), icon: Icon(_playingId == item.id ? Icons.graphic_eq : Icons.play_arrow), label: Text(_playingId == item.id ? 'অডিও চলছে' : 'অডিও শুনুন'))),"""
new = """    if (item.audioUrl.isNotEmpty || item.audioLocalPath.isNotEmpty) Padding(
      padding: const EdgeInsets.only(top: 8),
      child: Wrap(
        spacing: 8,
        runSpacing: 4,
        crossAxisAlignment: WrapCrossAlignment.center,
        children: [
          FilledButton.icon(
            onPressed: () => _play(item),
            icon: const Icon(Icons.play_arrow),
            label: const Text('Play'),
          ),
          OutlinedButton.icon(
            onPressed: _playingId == item.id ? _pauseResume : null,
            icon: Icon(_audioPaused ? Icons.play_arrow : Icons.pause),
            label: Text(_audioPaused ? 'Resume' : 'Pause'),
          ),
          OutlinedButton.icon(
            onPressed: _playingId == item.id ? _stopAudio : null,
            icon: const Icon(Icons.stop),
            label: const Text('Stop'),
          ),
          if (_playingId == item.id)
            Text(_audioPaused ? 'অডিও বিরতিতে আছে' : 'অডিও চলছে',
              style: const TextStyle(color: FatihaColors.emerald)),
        ],
      ),
    ),"""
assert old in s, "Expected original audio control was not found; refusing to modify an unknown source."
s = s.replace(old, new, 1)

p.write_text(s, encoding="utf-8")
print("Added always-visible Play, Pause/Resume and Stop controls.")

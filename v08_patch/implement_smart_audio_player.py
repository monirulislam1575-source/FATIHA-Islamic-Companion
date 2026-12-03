from pathlib import Path

p = Path("source/fatiha_android/lib/screens/dua_amal_screen.dart")
s = p.read_text(encoding="utf-8")

def replace_once(old, new, label):
    global s
    if old not in s:
        raise SystemExit(f"Expected source block not found: {label}")
    s = s.replace(old, new, 1)

replace_once(
"""  final _player = AudioPlayer();
  String? _category;
  int? _playingId;
  bool _audioPaused = false;
  StreamSubscription<void>? _completionSubscription;""",
"""  final _player = AudioPlayer();
  final _scrollController = ScrollController();
  String? _category;
  int? _playingId;
  bool _audioPaused = false;
  bool _audioMuted = false;
  Duration _audioPosition = Duration.zero;
  Duration _audioDuration = Duration.zero;
  late Future<List<IslamicContent>> _itemsFuture;
  StreamSubscription<void>? _completionSubscription;
  StreamSubscription<Duration>? _positionSubscription;
  StreamSubscription<Duration>? _durationSubscription;""",
"state fields")

replace_once(
"""  @override
  void initState() {
    super.initState();
    _completionSubscription = _player.onPlayerComplete.listen((_) {
      if (mounted) setState(() { _playingId = null; _audioPaused = false; });
    });
  }""",
"""  @override
  void initState() {
    super.initState();
    _itemsFuture = _load();
    _completionSubscription = _player.onPlayerComplete.listen((_) {
      if (mounted) setState(() {
        _playingId = null;
        _audioPaused = false;
        _audioPosition = _audioDuration;
      });
    });
    _positionSubscription = _player.onPositionChanged.listen((value) {
      if (mounted) setState(() => _audioPosition = value);
    });
    _durationSubscription = _player.onDurationChanged.listen((value) {
      if (mounted) setState(() => _audioDuration = value);
    });
  }

  void _refreshItems() {
    setState(() => _itemsFuture = _load());
  }""",
"init and streams")

replace_once(
"""    _completionSubscription?.cancel();
    _player.dispose();""",
"""    _completionSubscription?.cancel();
    _positionSubscription?.cancel();
    _durationSubscription?.cancel();
    _scrollController.dispose();
    _player.dispose();""",
"dispose subscriptions")

replace_once(
"""      await _player.stop();
      if (item.audioLocalPath.isNotEmpty && await File(item.audioLocalPath).exists()) {""",
"""      await _player.stop();
      if (mounted) setState(() {
        _playingId = item.id;
        _audioPaused = false;
        _audioPosition = Duration.zero;
        _audioDuration = Duration.zero;
      });
      await _player.setVolume(_audioMuted ? 0 : 1);
      if (item.audioLocalPath.isNotEmpty && await File(item.audioLocalPath).exists()) {""",
"play reset")

replace_once(
"""      if (mounted) setState(() { _playingId = null; _audioPaused = false; });
    } catch (_) {
      _message('অডিও বন্ধ করা যায়নি।');""",
"""      if (mounted) setState(() {
        _playingId = null;
        _audioPaused = false;
        _audioPosition = Duration.zero;
      });
    } catch (_) {
      _message('অডিও বন্ধ করা যায়নি।');""",
"stop reset")

replace_once(
"""  void _message(String value) {""",
"""  Future<void> _toggleMute() async {
    try {
      final nextMuted = !_audioMuted;
      await _player.setVolume(nextMuted ? 0 : 1);
      if (mounted) setState(() => _audioMuted = nextMuted);
    } catch (_) {
      _message('সাউন্ড নিয়ন্ত্রণ করা যায়নি।');
    }
  }

  Future<void> _seekAudio(double seconds) async {
    try {
      await _player.seek(Duration(seconds: seconds.round()));
    } catch (_) {
      _message('অডিওর অবস্থান পরিবর্তন করা যায়নি।');
    }
  }

  String _timeLabel(Duration value) {
    final total = value.inSeconds;
    final minutes = (total ~/ 60).toString().padLeft(2, '0');
    final seconds = (total % 60).toString().padLeft(2, '0');
    final hours = total ~/ 3600;
    if (hours > 0) return '${hours.toString().padLeft(2, '0')}:$minutes:$seconds';
    return '$minutes:$seconds';
  }

  void _message(String value) {""",
"mute seek and duration labels")

replace_once(
"""        child: TextField(controller: _search, onChanged: (_) => setState(() {}),""",
"""        child: TextField(controller: _search, onChanged: (_) => _refreshItems(),""",
"search refresh")

replace_once(
"""        future: _load(), builder: (context, snapshot) {""",
"""        future: _itemsFuture, builder: (context, snapshot) {""",
"cached future")

replace_once(
"""          return ListView.separated(padding: const EdgeInsets.fromLTRB(16, 8, 16, 90), itemCount: items.length,""",
"""          return ListView.separated(
            key: const PageStorageKey<String>('fatiha-dua-amal-list'),
            controller: _scrollController,
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 110),
            itemCount: items.length,""",
"stable list scroll")

replace_once(
"""      onSelected: (_) => setState(() => _category = value), selectedColor: FatihaColors.mist));""",
"""      onSelected: (_) { _category = value; _refreshItems(); }, selectedColor: FatihaColors.mist));""",
"category refresh")

replace_once(
"""      if (mounted) setState(() {});
    } catch (_) {
      _message('কন্টেন্ট সংরক্ষণ করা যায়নি। আবার চেষ্টা করুন।');""",
"""      if (mounted) _refreshItems();
    } catch (_) {
      _message('কন্টেন্ট সংরক্ষণ করা যায়নি। আবার চেষ্টা করুন।');""",
"refresh after edit")

replace_once(
"""        if (mounted) setState(() {});
      } catch (_) {
        _message('কন্টেন্ট মুছে ফেলা যায়নি। আবার চেষ্টা করুন।');""",
"""        if (mounted) _refreshItems();
      } catch (_) {
        _message('কন্টেন্ট মুছে ফেলা যায়নি। আবার চেষ্টা করুন。');""".replace("যায়নি。","যায়নি।"),
"refresh after delete")

replace_once(
"""onPressed: () async { await _repo.setFavorite(item.id!, !item.isFavorite); setState(() {}); },""",
"""onPressed: () async { await _repo.setFavorite(item.id!, !item.isFavorite); _refreshItems(); },""",
"refresh after favorite")

old = """    if (item.audioUrl.isNotEmpty || item.audioLocalPath.isNotEmpty) Padding(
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
new = """    if (item.audioUrl.isNotEmpty || item.audioLocalPath.isNotEmpty) Padding(
      padding: const EdgeInsets.only(top: 10),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Wrap(spacing: 8, runSpacing: 4, crossAxisAlignment: WrapCrossAlignment.center, children: [
          FilledButton.icon(onPressed: () => _play(item),
            icon: const Icon(Icons.play_arrow), label: const Text('Play')),
          OutlinedButton.icon(onPressed: _playingId == item.id ? _pauseResume : null,
            icon: Icon(_audioPaused ? Icons.play_arrow : Icons.pause),
            label: Text(_audioPaused ? 'Resume' : 'Pause')),
          OutlinedButton.icon(onPressed: _playingId == item.id ? _stopAudio : null,
            icon: const Icon(Icons.stop), label: const Text('Stop')),
          IconButton(tooltip: _audioMuted ? 'সাউন্ড চালু করুন' : 'সাউন্ড বন্ধ করুন',
            onPressed: _playingId == item.id ? _toggleMute : null,
            icon: Icon(_audioMuted ? Icons.volume_off : Icons.volume_up,
              color: FatihaColors.emerald)),
        ]),
        if (_playingId == item.id) ...[
          Slider(
            min: 0,
            max: (_audioDuration.inSeconds > 0 ? _audioDuration.inSeconds : 1).toDouble(),
            value: _audioPosition.inSeconds.clamp(
              0, _audioDuration.inSeconds > 0 ? _audioDuration.inSeconds : 1).toDouble(),
            onChanged: _audioDuration.inSeconds > 0 ? _seekAudio : null,
          ),
          Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
            Text(_timeLabel(_audioPosition),
              style: const TextStyle(fontSize: 12, color: FatihaColors.muted)),
            Text('বাকি ${_timeLabel(Duration(seconds: (_audioDuration.inSeconds -
              _audioPosition.inSeconds).clamp(0, _audioDuration.inSeconds).toInt()))}',
              style: const TextStyle(fontSize: 12, color: FatihaColors.muted)),
            Text(_timeLabel(_audioDuration),
              style: const TextStyle(fontSize: 12, color: FatihaColors.muted)),
          ]),
          Text(_audioPaused ? 'অডিও বিরতিতে আছে' :
            (_audioMuted ? 'সাউন্ড বন্ধ' : 'অডিও চলছে'),
            style: const TextStyle(fontSize: 12, color: FatihaColors.emerald)),
        ],
      ]),
    ),"""
replace_once(old, new, "expanded audio controls")

p.write_text(s, encoding="utf-8")
print("Smart Audio Player patch applied.")

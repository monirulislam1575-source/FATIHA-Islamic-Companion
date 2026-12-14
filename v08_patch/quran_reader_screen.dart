import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:audioplayers/audioplayers.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
import '../theme/app_theme.dart';

class QuranReaderScreen extends StatefulWidget {
  const QuranReaderScreen({super.key});
  @override
  State<QuranReaderScreen> createState() => _QuranReaderScreenState();
}

class _QuranReaderScreenState extends State<QuranReaderScreen> {
  bool loading = true;
  String? error;
  String query = '';
  int mode = 0;
  List<Map<String, dynamic>> surahs = [];
  Set<String> bookmarks = {};

  @override
  void initState() { super.initState(); loadSurahs(); }

  Future<void> loadSurahs() async {
    setState(() { loading = true; error = null; });
    try {
      final prefs = await SharedPreferences.getInstance();
      final response = await http.get(Uri.parse('https://api.alquran.cloud/v1/surah')).timeout(const Duration(seconds: 25));
      if (response.statusCode != 200) throw Exception('Surah list request failed');
      final body = jsonDecode(response.body) as Map<String, dynamic>;
      final data = (body['data'] as List).cast<Map<String, dynamic>>();
      if (!mounted) return;
      setState(() {
        surahs = data;
        bookmarks = (prefs.getStringList('fatiha_quran_bookmarks_v1') ?? <String>[]).toSet();
        loading = false;
      });
    } catch (_) {
      if (!mounted) return;
      setState(() { loading = false; error = 'কুরআনের সূচি আনা যায়নি। ইন্টারনেট সংযোগ পরীক্ষা করে আবার চেষ্টা করুন।'; });
    }
  }

  Future<void> toggleBookmark(String key) async {
    final next = Set<String>.from(bookmarks);
    if (next.contains(key)) { next.remove(key); } else { next.add(key); }
    setState(() { bookmarks = next; });
    final prefs = await SharedPreferences.getInstance();
    await prefs.setStringList('fatiha_quran_bookmarks_v1', next.toList());
  }

  void openReader({Map<String, dynamic>? surah, int? juz}) {
    Navigator.of(context).push(MaterialPageRoute<void>(
      builder: (_) => QuranTextScreen(surah: surah, juz: juz, bookmarks: bookmarks, onBookmark: toggleBookmark),
    ));
  }

  @override
  Widget build(BuildContext context) {
    final filtered = surahs.where((s) {
      final text = '${s['number']} ${s['name']} ${s['englishName']} ${s['englishNameTranslation']}';
      return text.toLowerCase().contains(query.toLowerCase());
    }).toList();

    return Scaffold(
      appBar: AppBar(title: const Text('আল-কুরআন'), centerTitle: true),
      body: loading
          ? const Center(child: CircularProgressIndicator())
          : error != null
              ? Center(child: Column(mainAxisSize: MainAxisSize.min, children: [
                  Text(error!, textAlign: TextAlign.center),
                  FilledButton(onPressed: loadSurahs, child: const Text('আবার চেষ্টা করুন')),
                ]))
              : Column(children: [
                  Padding(
                    padding: const EdgeInsets.all(12),
                    child: SegmentedButton<int>(
                      segments: const [
                        ButtonSegment<int>(value: 0, label: Text('সূরা')),
                        ButtonSegment<int>(value: 1, label: Text('পারা')),
                      ],
                      selected: <int>{mode},
                      onSelectionChanged: (v) => setState(() { mode = v.first; }),
                    ),
                  ),
                  if (mode == 0)
                    Padding(
                      padding: const EdgeInsets.fromLTRB(14, 0, 14, 10),
                      child: TextField(
                        onChanged: (v) => setState(() { query = v; }),
                        decoration: const InputDecoration(prefixIcon: Icon(Icons.search), hintText: 'সূরার নাম বা নম্বর লিখুন'),
                      ),
                    ),
                  Expanded(
                    child: mode == 0
                        ? ListView.separated(
                            padding: const EdgeInsets.all(12),
                            itemCount: filtered.length,
                            separatorBuilder: (_, __) => const Divider(height: 1),
                            itemBuilder: (context, index) {
                              final s = filtered[index];
                              return ListTile(
                                leading: CircleAvatar(child: Text('${s['number']}')),
                                title: Text('${s['englishName']} · ${s['name']}'),
                                subtitle: Text('${s['englishNameTranslation']} · ${s['numberOfAyahs']} আয়াত'),
                                trailing: const Icon(Icons.chevron_right),
                                onTap: () => openReader(surah: s),
                              );
                            },
                          )
                        : ListView.builder(
                            itemCount: 30,
                            itemBuilder: (context, index) {
                              final n = index + 1;
                              return ListTile(
                                leading: CircleAvatar(child: Text('$n')),
                                title: Text('পারা $n'),
                                subtitle: const Text('আরবি কুরআন ও বাংলা অর্থ'),
                                trailing: const Icon(Icons.chevron_right),
                                onTap: () => openReader(juz: n),
                              );
                            },
                          ),
                  ),
                ]),
    );
  }
}

class QuranTextScreen extends StatefulWidget {
  final Map<String, dynamic>? surah;
  final int? juz;
  final Set<String> bookmarks;
  final Future<void> Function(String) onBookmark;

  const QuranTextScreen({super.key, this.surah, this.juz, required this.bookmarks, required this.onBookmark});
  @override
  State<QuranTextScreen> createState() => _QuranTextScreenState();
}

class _QuranTextScreenState extends State<QuranTextScreen> {
  final AudioPlayer _audioPlayer = AudioPlayer();
  int? _currentAyahIndex;
  bool _isPlaying = false;
  bool _playSurahQueue = false;
  Set<String> _localBookmarks = <String>{};
  bool loading = true;
  String? error;
  List<dynamic> arabicAyahs = [];
  List<dynamic> bengaliAyahs = [];

  @override
  void initState() {
    super.initState();
    _localBookmarks = Set<String>.from(widget.bookmarks);
    _audioPlayer.onPlayerStateChanged.listen((state) {
      if (mounted) setState(() => _isPlaying = state == PlayerState.playing);
    });
    _audioPlayer.onPlayerComplete.listen((_) {
      if (_playSurahQueue && _currentAyahIndex != null) {
        final next = _currentAyahIndex! + 1;
        if (next < arabicAyahs.length) {
          _playAyah(next, continueQueue: true);
        } else if (mounted) {
          setState(() { _playSurahQueue = false; _isPlaying = false; });
        }
      }
    });
    loadAyahs();
  }

  Future<void> _playAyah(int index, {bool continueQueue = false}) async {
    if (index < 0 || index >= arabicAyahs.length) return;
    final ayah = arabicAyahs[index] as Map<String, dynamic>;
    final globalNumber = ayah['number'];
    if (globalNumber is! int) return;
    if (mounted) setState(() {
      _currentAyahIndex = index;
      if (!continueQueue) _playSurahQueue = false;
    });
    await _audioPlayer.stop();
    await _audioPlayer.play(UrlSource('https://cdn.islamic.network/quran/audio/64/ar.alafasy/$globalNumber.mp3'));
  }

  Future<void> _playWholeSurah() async {
    if (arabicAyahs.isEmpty) return;
    if (mounted) setState(() => _playSurahQueue = true);
    await _playAyah(0, continueQueue: true);
  }

  Future<void> _toggleAudio() async {
    if (_isPlaying) {
      await _audioPlayer.pause();
    } else if (_currentAyahIndex != null) {
      await _audioPlayer.resume();
    } else {
      await _playWholeSurah();
    }
  }

  Future<void> _toggleLocalBookmark(String key) async {
    setState(() {
      if (_localBookmarks.contains(key)) { _localBookmarks.remove(key); }
      else { _localBookmarks.add(key); }
    });
    await widget.onBookmark(key);
  }

  @override
  void dispose() {
    _audioPlayer.dispose();
    super.dispose();
  }

  Future<void> loadAyahs() async {
    try {
      final int number;
      final String type;
      if (widget.surah != null) {
        number = widget.surah!['number'] as int;
        type = 'surah';
      } else {
        number = widget.juz!;
        type = 'juz';
      }
      final uri = Uri.parse('https://api.alquran.cloud/v1/$type/$number/editions/quran-uthmani,bn.bengali');
      final response = await http.get(uri).timeout(const Duration(seconds: 30));
      if (response.statusCode != 200) throw Exception('Ayah request failed');
      final body = jsonDecode(response.body) as Map<String, dynamic>;
      final editions = body['data'] as List<dynamic>;
      if (editions.length < 2) throw Exception('Missing editions');
      final ar = editions[0]['ayahs'] as List<dynamic>;
      final bn = editions[1]['ayahs'] as List<dynamic>;
      if (ar.length != bn.length) throw Exception('Ayah count mismatch');
      if (!mounted) return;
      setState(() { arabicAyahs = ar; bengaliAyahs = bn; loading = false; });
    } catch (_) {
      if (!mounted) return;
      setState(() { loading = false; error = 'কুরআনের আয়াত লোড করা যায়নি। ইন্টারনেট সংযোগ পরীক্ষা করে আবার চেষ্টা করুন।'; });
    }
  }

  @override
  Widget build(BuildContext context) {
    final title = widget.surah != null ? widget.surah!['englishName'].toString() : 'পারা ${widget.juz}';
    return Scaffold(
      appBar: AppBar(
        title: Text(title),
        actions: [
          IconButton(
            tooltip: 'পুরো সূরা চালান',
            onPressed: loading || error != null ? null : _playWholeSurah,
            icon: const Icon(Icons.play_circle_fill),
          ),
          IconButton(
            tooltip: _isPlaying ? 'বিরতি' : 'চালু / আবার শুরু',
            onPressed: loading || error != null ? null : _toggleAudio,
            icon: Icon(_isPlaying ? Icons.pause_circle_filled : Icons.play_circle_outline),
          ),
        ],
      ),
      body: loading
          ? const Center(child: CircularProgressIndicator())
          : error != null
              ? Center(child: Column(mainAxisSize: MainAxisSize.min, children: [
                  Text(error!, textAlign: TextAlign.center),
                  FilledButton(onPressed: loadAyahs, child: const Text('আবার চেষ্টা করুন')),
                ]))
              : ListView.builder(
                  padding: const EdgeInsets.all(12),
                  itemCount: arabicAyahs.length,
                  itemBuilder: (context, index) {
                    final a = arabicAyahs[index] as Map<String, dynamic>;
                    final b = bengaliAyahs[index] as Map<String, dynamic>;
                    final surahData = a['surah'];
                    final int surahNumber = surahData is Map && surahData['number'] is int
                        ? surahData['number'] as int
                        : (widget.surah?['number'] as int? ?? 0);
                    final ayahNumber = a['numberInSurah'];
                    final key = '$surahNumber:$ayahNumber';
                    final saved = _localBookmarks.contains(key);
                    final isCurrent = _currentAyahIndex == index;
                    return Card(
                      color: isCurrent ? FatihaColors.gold.withValues(alpha: 0.16) : null,
                      margin: const EdgeInsets.only(bottom: 10),
                      child: Padding(
                        padding: const EdgeInsets.all(16),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            Row(children: [
                              Text('আয়াত $ayahNumber', style: const TextStyle(color: FatihaColors.muted)),
                              IconButton(
                                tooltip: 'আয়াত চালান',
                                onPressed: () => _playAyah(index),
                                icon: Icon(_currentAyahIndex == index && _isPlaying ? Icons.graphic_eq : Icons.play_arrow, color: FatihaColors.emerald),
                              ),
                              IconButton(
                                tooltip: 'বুকমার্ক',
                                onPressed: () => _toggleLocalBookmark(key),
                                icon: Icon(saved ? Icons.bookmark : Icons.bookmark_border, color: FatihaColors.emerald),
                              ),
                            ]),
                            Text(a['text'] as String, textAlign: TextAlign.right, textDirection: TextDirection.rtl,
                              style: const TextStyle(fontSize: 27, height: 2, color: FatihaColors.ink)),
                            const SizedBox(height: 12),
                            Text(b['text'] as String, style: const TextStyle(fontSize: 15, height: 1.7, color: FatihaColors.ink)),
                            const SizedBox(height: 8),
                            Text('তিলাওয়াত: মিশারি রাশিদ আল-আফাসি · Al Quran Cloud', style: const TextStyle(fontSize: 10, color: FatihaColors.muted)),
                            const SizedBox(height: 6),
                            Text('সূরা $surahNumber · আয়াত $ayahNumber', style: const TextStyle(fontSize: 11, color: FatihaColors.muted)),
                          ],
                        ),
                      ),
                    );
                  },
                ),
    );
  }
}

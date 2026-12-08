from pathlib import Path

screen_path = Path("source/fatiha_android/lib/screens/dua_amal_screen.dart")
screen = screen_path.read_text(encoding="utf-8")

old = """  void _refreshItems() {
    setState(() => _itemsFuture = _load());
  }"""
new = """  void _refreshItems() {
    if (!mounted) return;
    setState(() {
      _itemsFuture = _load();
    });
  }"""

if old not in screen:
    if new in screen:
        print("Refresh handler already uses a synchronous setState callback.")
    else:
        raise SystemExit("Could not locate _refreshItems handler; refusing unsafe patch.")
else:
    screen = screen.replace(old, new, 1)
    screen_path.write_text(screen, encoding="utf-8")
    print("Fixed _refreshItems: setState callback no longer returns a Future.")

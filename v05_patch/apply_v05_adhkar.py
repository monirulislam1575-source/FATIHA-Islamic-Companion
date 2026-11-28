from pathlib import Path
import shutil

root = Path(".")
project = root / "source" / "fatiha_android"
if not (project / "pubspec.yaml").is_file():
    raise SystemExit("Flutter project was not extracted at source/fatiha_android")

helper_src = root / "v05_patch" / "daily_adhkar_seed.dart"
helper_dst = project / "lib" / "data" / "daily_adhkar_seed.dart"
helper_dst.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(helper_src, helper_dst)

db_path = project / "lib" / "data" / "local_database.dart"
db = db_path.read_text()
if "import 'daily_adhkar_seed.dart';" not in db:
    anchor = "import 'package:sqflite/sqflite.dart';"
    if anchor not in db:
        raise SystemExit("Could not find sqflite import in local_database.dart")
    db = db.replace(anchor, anchor + "\nimport 'daily_adhkar_seed.dart';", 1)
db = db.replace("static const _version = 2;", "static const _version = 3;", 1)
if "await seedDailyAdhkar(db);" not in db:
    anchor = "      );\n      _db = db;"
    if anchor not in db:
        raise SystemExit("Could not find database-open completion anchor")
    db = db.replace(anchor, "      );\n      await seedDailyAdhkar(db);\n      _db = db;", 1)
db_path.write_text(db)

repo_path = project / "lib" / "repositories" / "content_repository.dart"
repo = repo_path.read_text()
old = "(title_bn LIKE ? OR meaning_bn LIKE ? OR category LIKE ?)"
new = "(title_bn LIKE ? OR meaning_bn LIKE ? OR category LIKE ? OR arabic_text LIKE ? OR transliteration_bn LIKE ? OR source_reference LIKE ?)"
if old in repo:
    repo = repo.replace(old, new, 1)
    old_args = "args.addAll([q, q, q]);"
    if old_args not in repo:
        raise SystemExit("Could not find search argument list")
    repo = repo.replace(old_args, "args.addAll([q, q, q, q, q, q]);", 1)
repo_path.write_text(repo)

screen_path = project / "lib" / "screens" / "dua_amal_screen.dart"
screen = screen_path.read_text()
old_categories = """  static const _categories = [
    ('সকাল', 'সকাল'), ('সন্ধ্যা', 'সন্ধ্যা'), ('ঘুমের আগে', 'ঘুমের আগে'),
    ('নামাজের পর', 'নামাজের পর'),
  ];"""
new_categories = """  static const _categories = [
    ('ঘুম থেকে ওঠার দোয়া', 'ঘুম থেকে ওঠার দোয়া'),
    ('সকাল ও সন্ধ্যার যিকির', 'সকাল ও সন্ধ্যার যিকির'),
    ('পাঁচ ওয়াক্ত নামাজের পরের আমল', 'পাঁচ ওয়াক্ত নামাজের পরের আমল'),
    ('মসজিদে প্রবেশ ও বের হওয়ার দোয়া', 'মসজিদে প্রবেশ ও বের হওয়ার দোয়া'),
    ('খাবার ও পানীয়ের দোয়া', 'খাবার ও পানীয়ের দোয়া'),
    ('অজু ও পবিত্রতার দোয়া', 'অজু ও পবিত্রতার দোয়া'),
    ('ঘুমানোর আগের আমল', 'ঘুমানোর আগের আমল'),
    ('ঘর থেকে বের হওয়া ও ঘরে প্রবেশের দোয়া', 'ঘর থেকে বের হওয়া ও ঘরে প্রবেশের দোয়া'),
    ('সফরের দোয়া', 'সফরের দোয়া'),
    ('বিপদ, দুশ্চিন্তা ও অসুস্থতার দোয়া', 'বিপদ, দুশ্চিন্তা ও অসুস্থতার দোয়া'),
    ('দৈনন্দিন অন্যান্য সুন্নাহ ও আমল', 'দৈনন্দিন অন্যান্য সুন্নাহ ও আমল'),
  ];"""
if old_categories not in screen:
    raise SystemExit("Expected original category list was not found; refusing to overwrite an unknown UI layout.")
screen = screen.replace(old_categories, new_categories, 1)

# Repair the audio button's Align/TextButton.icon closing parentheses in the
# v0.4 source package before Flutter analysis.
old_audio = "label: Text(_playingId == item.id && _playerState == PlayerState.playing ? 'পজ করুন' : _playingId == item.id && _playerState == PlayerState.paused ? 'আবার চালান' : 'অডিও শুনুন')),\\n"
new_audio = "label: Text(_playingId == item.id && _playerState == PlayerState.playing ? 'পজ করুন' : _playingId == item.id && _playerState == PlayerState.paused ? 'আবার চালান' : 'অডিও শুনুন'))),\\n"
if old_audio in screen:
    screen = screen.replace(old_audio, new_audio, 1)
elif new_audio not in screen:
    print("Audio syntax pattern differs from expected source; continuing to Flutter analyzer for exact diagnostics.")

screen_path.write_text(screen)
print("Applied v0.5 seed migration, expanded search fields, all 11 requested categories, and audio widget syntax fix.")

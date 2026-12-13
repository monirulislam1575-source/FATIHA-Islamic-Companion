import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
import '../theme/app_theme.dart';

class QuranReaderScreen extends StatefulWidget {
  const QuranReaderScreen({super.key});
  @override
  State<QuranReaderScreen> createState() => _QuranReaderScreenState();
}
class _QuranReaderScreenState extends State<QuranReaderScreen> {
  bool loading=true; String? error; String query=''; int mode=0;
  List<Map<String,dynamic>> surahs=[]; Set<String> bookmarks={};
  @override void initState(){super.initState(); load();}
  Future<void> load() async {
    try {
      final prefs=await SharedPreferences.getInstance();
      final r=await http.get(Uri.parse('https://api.alquran.cloud/v1/surah')).timeout(const Duration(seconds:20));
      if(r.statusCode!=200) throw Exception('HTTP ${r.statusCode}');
      final d=((jsonDecode(r.body) as Map)['data'] as List).cast<Map<String,dynamic>>();
      if(!mounted)return; setState(()=>{surahs=d,bookmarks=(prefs.getStringList('fatiha_quran_bookmarks_v1')??[]).toSet(),loading=false,error=null});
    } catch(_){if(mounted)setState(()=>{loading=false,error='কুরআনের সূচি পাওয়া যায়নি। ইন্টারনেট সংযোগ পরীক্ষা করে আবার চেষ্টা করুন।'});}
  }
  Future<void> bookmark(String key) async {
    setState(()=>bookmarks.contains(key)?bookmarks.remove(key):bookmarks.add(key));
    final p=await SharedPreferences.getInstance(); await p.setStringList('fatiha_quran_bookmarks_v1',bookmarks.toList());
  }
  @override Widget build(BuildContext context){
    final list=surahs.where((s)=>'${s['number']} ${s['name']} ${s['englishName']}'.toLowerCase().contains(query.toLowerCase())).toList();
    return Scaffold(appBar:AppBar(title:const Text('আল-কুরআন'),centerTitle:true),
      body:loading?const Center(child:CircularProgressIndicator()):error!=null?Center(child:Column(mainAxisSize:MainAxisSize.min,children:[Text(error!),FilledButton(onPressed:load,child:const Text('আবার চেষ্টা করুন'))])):Column(children:[
        Padding(padding:const EdgeInsets.all(12),child:SegmentedButton<int>(segments:const [ButtonSegment(value:0,label:Text('সূরা')),ButtonSegment(value:1,label:Text('পারা'))],selected:{mode},onSelectionChanged:(v)=>setState(()=>mode=v.first))),
        if(mode==0) Padding(padding:const EdgeInsets.fromLTRB(14,0,14,10),child:TextField(onChanged:(v)=>setState(()=>query=v),decoration:const InputDecoration(prefixIcon:Icon(Icons.search),hintText:'সূরার নাম বা নম্বর লিখুন'))),
        Expanded(child:mode==0?ListView.separated(padding:const EdgeInsets.all(12),itemCount:list.length,separatorBuilder:(_,__)=>const Divider(),itemBuilder:(c,i){final s=list[i];return ListTile(leading:CircleAvatar(child:Text('${s['number']}')),title:Text('${s['englishName']} · ${s['name']}'),subtitle:Text('${s['englishNameTranslation']} · ${s['numberOfAyahs']} আয়াত'),trailing:const Icon(Icons.chevron_right),onTap:()=>Navigator.push(context,MaterialPageRoute(builder:(_)=>QuranTextScreen(surah:s,bookmarks:bookmarks,onBookmark:bookmark)));}):ListView.builder(itemCount:30,itemBuilder:(c,i)=>ListTile(leading:CircleAvatar(child:Text('${i+1}')),title:Text('পারা ${i+1}'),subtitle:const Text('আরবি পাঠ ও বাংলা অর্থ'),trailing:const Icon(Icons.chevron_right),onTap:()=>Navigator.push(context,MaterialPageRoute(builder:(_)=>QuranTextScreen(juz:i+1,bookmarks:bookmarks,onBookmark:bookmark)))))),
      ]));
  }
}

class QuranTextScreen extends StatefulWidget {
  final Map<String,dynamic>? surah; final int? juz; final Set<String> bookmarks; final Future<void> Function(String) onBookmark;
  const QuranTextScreen({super.key,this.surah,this.juz,required this.bookmarks,required this.onBookmark});
  @override State<QuranTextScreen> createState()=>_QuranTextScreenState();
}
class _QuranTextScreenState extends State<QuranTextScreen>{
  bool loading=true; String? error; List<dynamic> ar=[]; List<dynamic> bn=[];
  @override void initState(){super.initState();load();}
  Future<void> load() async {
    try{
      final n=widget.surah?['number']??widget.juz;
      final kind=widget.surah==null?'juz':'surah';
      final r=await http.get(Uri.parse('https://api.alquran.cloud/v1/$kind/$n/editions/quran-uthmani,bn.bengali')).timeout(const Duration(seconds:25));
      if(r.statusCode!=200)throw Exception();
      final d=((jsonDecode(r.body) as Map)['data'] as List);
      if(d.length<2)throw Exception();
      if(!mounted)return;setState(()=>{ar=d[0]['ayahs'] as List,bn=d[1]['ayahs'] as List,loading=false});
    }catch(_){if(mounted)setState(()=>{loading=false,error='পাঠ লোড করা যায়নি। আবার চেষ্টা করুন।'});}
  }
  @override Widget build(BuildContext context)=>Scaffold(appBar:AppBar(title:Text(widget.surah?['englishName']??'পারা ${widget.juz}')),body:loading?const Center(child:CircularProgressIndicator()):error!=null?Center(child:Text(error!)):ListView.builder(padding:const EdgeInsets.all(12),itemCount:ar.length,itemBuilder:(c,i){
    final a=ar[i] as Map;final b=bn[i] as Map;final sn=a['surah']?['number']??widget.surah?['number']??0;final no=a['numberInSurah'];final key='$sn:$no';final saved=widget.bookmarks.contains(key);
    return Card(margin:const EdgeInsets.only(bottom:10),child:Padding(padding:const EdgeInsets.all(16),child:Column(crossAxisAlignment:CrossAxisAlignment.stretch,children:[
      Row(children:[Text('আয়াত $no',style:const TextStyle(color:FatihaColors.muted)),const Spacer(),IconButton(onPressed:()=>widget.onBookmark(key),icon:Icon(saved?Icons.bookmark:Icons.bookmark_border,color:FatihaColors.emerald))]),
      Text(a['text'],textAlign:TextAlign.right,textDirection:TextDirection.rtl,style:const TextStyle(fontSize:27,height:2,color:FatihaColors.ink)),
      const SizedBox(height:12),Text(b['text'],style:const TextStyle(fontSize:15,height:1.7,color:FatihaColors.ink)),
      const SizedBox(height:6),Text('সূরা $sn · আয়াত $no',style:const TextStyle(fontSize:11,color:FatihaColors.muted))
    ])));
  }));
}

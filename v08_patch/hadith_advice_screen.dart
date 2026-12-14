import 'package:flutter/material.dart';
import 'package:sqflite/sqflite.dart';
import '../data/local_database.dart';
import '../theme/app_theme.dart';

const _seed = <Map<String,Object?>>[
 {'slug':'bukhari-1','type':'হাদিস','category':'নিয়ত ও ইখলাস','title_bn':'কাজের প্রতিদান নিয়তের ওপর নির্ভরশীল','arabic_text':'إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ، وَإِنَّمَا لِكُلِّ امْرِئٍ مَا نَوَى','meaning_bn':'নিশ্চয়ই কাজের ফলাফল নিয়তের ওপর নির্ভরশীল, আর প্রত্যেক ব্যক্তি তাই পাবে যা সে নিয়ত করেছে।','explanation_bn':'ইবাদত ও ভালো কাজ আল্লাহর সন্তুষ্টির জন্য আন্তরিক নিয়তে করা উচিত।','source_reference':'সহিহ আল-বুখারি ১; সহিহ মুসলিম ১৯০৭','authenticity':'সহিহ','source_url':'https://sunnah.com/bukhari:1'},
 {'slug':'bukhari-13','type':'হাদিস','category':'ভ্রাতৃত্ব ও সদাচার','title_bn':'অন্যের জন্যও নিজের মতো কল্যাণ কামনা','arabic_text':'لَا يُؤْمِنُ أَحَدُكُمْ حَتَّى يُحِبَّ لِأَخِيهِ مَا يُحِبُّ لِنَفْسِهِ','meaning_bn':'তোমাদের কেউ ততক্ষণ পূর্ণ মুমিন হতে পারবে না, যতক্ষণ না সে তার ভাইয়ের জন্য তা-ই ভালোবাসে, যা নিজের জন্য ভালোবাসে।','explanation_bn':'অন্যের অধিকার, কল্যাণ ও সম্মানকে নিজের মতো গুরুত্ব দিতে হবে।','source_reference':'সহিহ আল-বুখারি ১৩; সহিহ মুসলিম ৪৫','authenticity':'সহিহ','source_url':'https://sunnah.com/bukhari:13'},
 {'slug':'bukhari-6018','type':'হাদিস','category':'কথাবার্তা ও প্রতিবেশী','title_bn':'ভালো কথা বলো, নতুবা নীরব থাকো','arabic_text':'مَنْ كَانَ يُؤْمِنُ بِاللَّهِ وَالْيَوْمِ الْآخِرِ فَلْيَقُلْ خَيْرًا أَوْ لِيَصْمُتْ','meaning_bn':'যে ব্যক্তি আল্লাহ ও শেষ দিনের প্রতি বিশ্বাস রাখে, সে যেন ভালো কথা বলে অথবা নীরব থাকে।','explanation_bn':'কথা বলার আগে তার সত্যতা, প্রয়োজনীয়তা ও উপকারিতা বিবেচনা করা উচিত। একই হাদিসে প্রতিবেশীকে কষ্ট না দেওয়া ও মেহমানকে সম্মান করার কথাও এসেছে।','source_reference':'সহিহ আল-বুখারি ৬০১৮ (হাদিসের অংশ)','authenticity':'সহিহ','source_url':'https://sunnah.com/bukhari/78/49'},
 {'slug':'muslim-2699','type':'হাদিস','category':'জ্ঞান অর্জন','title_bn':'জ্ঞান অন্বেষণের পথ জান্নাতের পথ সহজ করে','arabic_text':'وَمَنْ سَلَكَ طَرِيقًا يَلْتَمِسُ فِيهِ عِلْمًا سَهَّلَ اللَّهُ لَهُ بِهِ طَرِيقًا إِلَى الْجَنَّةِ','meaning_bn':'যে ব্যক্তি জ্ঞান অন্বেষণের উদ্দেশ্যে কোনো পথে চলে, আল্লাহ তার জন্য এর মাধ্যমে জান্নাতের পথ সহজ করে দেন।','explanation_bn':'উপকারী দ্বীনি জ্ঞান শেখা ও সে অনুযায়ী আমল করার চেষ্টা করা উচিত।','source_reference':'সহিহ মুসলিম ২৬৯৯a (হাদিসের অংশ)','authenticity':'সহিহ','source_url':'https://sunnah.com/muslim:2699a'},
 {'slug':'muslim-55','type':'হাদিস','category':'দ্বীনের আন্তরিকতা','title_bn':'দ্বীন হলো কল্যাণকামিতা','arabic_text':'الدِّينُ النَّصِيحَةُ','meaning_bn':'দ্বীন হলো আন্তরিক কল্যাণকামিতা।','explanation_bn':'আল্লাহ, তাঁর কিতাব, রাসুল, মুসলিমদের নেতা ও সাধারণ মুসলিমদের প্রতি আন্তরিকতা ও কল্যাণকামিতা এই হাদিসের আলোচ্য বিষয়।','source_reference':'সহিহ মুসলিম ৫৫a (হাদিসের অংশ)','authenticity':'সহিহ','source_url':'https://sunnah.com/muslim:55a'},
 {'slug':'quran-2-83','type':'উপদেশ','category':'সদাচার ও মানবিকতা','title_bn':'মানুষের সঙ্গে উত্তম কথা বলো','arabic_text':'وَقُولُوا لِلنَّاسِ حُسْنًا','meaning_bn':'মানুষের সঙ্গে উত্তম কথা বলো।','explanation_bn':'কথাবার্তায় ভদ্রতা, কোমলতা ও ন্যায়পরায়ণতা বজায় রাখার শিক্ষা।','source_reference':'আল-কুরআন, সূরা আল-বাকারা ২:৮৩ (আয়াতের অংশ)','authenticity':'কুরআনের আয়াত','source_url':'https://quran.com/2/83'},
 {'slug':'quran-16-90','type':'উপদেশ','category':'ন্যায় ও উত্তম চরিত্র','title_bn':'ন্যায়বিচার ও সদাচার অবলম্বন করো','arabic_text':'إِنَّ اللَّهَ يَأْمُرُ بِالْعَدْلِ وَالْإِحْسَانِ','meaning_bn':'নিশ্চয়ই আল্লাহ ন্যায়বিচার ও সদাচারের নির্দেশ দেন।','explanation_bn':'নিজের ও অন্যের অধিকারে ন্যায়পরায়ণ থাকা এবং মানুষের সঙ্গে উত্তম আচরণ করা।','source_reference':'আল-কুরআন, সূরা আন-নাহল ১৬:৯০ (আয়াতের অংশ)','authenticity':'কুরআনের আয়াত','source_url':'https://quran.com/16/90'},
 {'slug':'quran-94-5-6','type':'উপদেশ','category':'ধৈর্য ও আশা','title_bn':'কষ্টের সঙ্গেই স্বস্তি রয়েছে','arabic_text':'فَإِنَّ مَعَ الْعُسْرِ يُسْرًا ۝ إِنَّ مَعَ الْعُسْرِ يُسْرًا','meaning_bn':'নিশ্চয়ই কষ্টের সঙ্গেই স্বস্তি রয়েছে। নিশ্চয়ই কষ্টের সঙ্গেই স্বস্তি রয়েছে।','explanation_bn':'কঠিন সময়ে ধৈর্য ধারণ, আল্লাহর ওপর ভরসা এবং বৈধ উপায়ে চেষ্টা চালিয়ে যাওয়ার শিক্ষা।','source_reference':'আল-কুরআন, সূরা আশ-শারহ ৯৪:৫–৬','authenticity':'কুরআনের আয়াত','source_url':'https://quran.com/94/5-6'}
];

class HadithAdviceScreen extends StatefulWidget {
 const HadithAdviceScreen({super.key,this.favoritesOnly=false});
 final bool favoritesOnly;
 @override State<HadithAdviceScreen> createState()=>_HadithAdviceScreenState();
}
class _HadithAdviceScreenState extends State<HadithAdviceScreen>{
 final _search=TextEditingController(); String _type='সব'; bool _onlyFavorites=false;
 late Future<List<Map<String,Object?>>> _future;
 Future<Database> get _db async{
  final db=await LocalDatabase.instance.database;
  await db.execute('''CREATE TABLE IF NOT EXISTS hadith_items(id INTEGER PRIMARY KEY AUTOINCREMENT,slug TEXT NOT NULL UNIQUE,type TEXT NOT NULL,category TEXT NOT NULL,title_bn TEXT NOT NULL,arabic_text TEXT NOT NULL,meaning_bn TEXT NOT NULL,explanation_bn TEXT NOT NULL,source_reference TEXT NOT NULL,authenticity TEXT NOT NULL,source_url TEXT NOT NULL,is_favorite INTEGER NOT NULL DEFAULT 0)''');
  final b=db.batch();for(final x in _seed){b.insert('hadith_items',x,conflictAlgorithm:ConflictAlgorithm.ignore);}await b.commit(noResult:true);return db;
 }
 Future<List<Map<String,Object?>>> _load()async{
  final db=await _db;final w=<String>[];final a=<Object>[];
  if(!widget.favoritesOnly&&_type!='সব'){w.add('type = ?');a.add(_type);}
  if(widget.favoritesOnly||_onlyFavorites)w.add('is_favorite = 1');
  final q=_search.text.trim();if(q.isNotEmpty){w.add('(title_bn LIKE ? OR arabic_text LIKE ? OR meaning_bn LIKE ? OR category LIKE ? OR source_reference LIKE ?)');final p='%'+q+'%';a.addAll([p,p,p,p,p]);}
  return db.query('hadith_items',where:w.isEmpty?null:w.join(' AND '),whereArgs:a,orderBy:'id ASC');
 }
 @override void initState(){super.initState();_future=_load();}
 @override void dispose(){_search.dispose();super.dispose();}
 void _refresh(){if(mounted)setState(()=>_future=_load());}
 void _selectFilter(String type,{bool favorites=false}){
  setState((){_type=type;_onlyFavorites=favorites;_future=_load();});
 }
 Future<void> _addItem() async {
  final data=await showDialog<Map<String,String>>(context:context,builder:(_)=>const _HadithEditorDialog());
  if(data==null)return;
  final db=await _db;
  await db.insert('hadith_items',{'slug':'custom-'+DateTime.now().microsecondsSinceEpoch.toString(),...data,'is_favorite':0});
  _selectFilter('সব');
  if(mounted)ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content:Text('নতুন কনটেন্ট যোগ হয়েছে।')));
 }
 Future<void> _editItem(Map<String,Object?> item) async {
  final data=await showDialog<Map<String,String>>(context:context,builder:(_)=>_HadithEditorDialog(item:item));
  if(data==null)return;
  final db=await _db;
  await db.update('hadith_items',data,where:'id = ?',whereArgs:[item['id']]);
  _refresh();
 }
 Future<void> _deleteItem(Map<String,Object?> item) async {
  final ok=await showDialog<bool>(context:context,builder:(ctx)=>AlertDialog(
   title:const Text('কনটেন্ট মুছে ফেলবেন?'),
   content:Text('“'+item['title_bn'].toString()+'” মুছে যাবে।'),
   actions:[
    TextButton(onPressed:()=>Navigator.pop(ctx,false),child:const Text('বাতিল')),
    FilledButton(onPressed:()=>Navigator.pop(ctx,true),child:const Text('মুছে ফেলুন')),
   ],
  ));
  if(ok!=true)return;
  final db=await _db;
  await db.delete('hadith_items',where:'id = ?',whereArgs:[item['id']]);
  _refresh();
 }
 Future<void> _toggle(Map<String,Object?> x)async{final db=await _db;await db.update('hadith_items',{'is_favorite':(x['is_favorite'] as int)==1?0:1},where:'id = ?',whereArgs:[x['id']]);_refresh();}
 @override
 Widget build(BuildContext context) {
  return Scaffold(
   appBar: AppBar(title: Text(widget.favoritesOnly ? 'প্রিয় হাদিস ও উপদেশ' : 'হাদিস ও উপদেশ')),
   floatingActionButton: widget.favoritesOnly ? null : FloatingActionButton.extended(
    onPressed:_addItem,icon:const Icon(Icons.add),label:const Text('কনটেন্ট যোগ করুন'),
    backgroundColor:FatihaColors.emerald,foregroundColor:Colors.white,
   ),
   body: Column(children: [
    if (!widget.favoritesOnly)
     Padding(padding:const EdgeInsets.fromLTRB(16,14,16,8),child:TextField(controller:_search,onChanged:(_) => _refresh(),decoration:InputDecoration(hintText:'হাদিস, বিষয় বা উপদেশ খুঁজুন',prefixIcon:const Icon(Icons.search),filled:true,fillColor:FatihaColors.white,border:OutlineInputBorder(borderRadius:BorderRadius.circular(16),borderSide:BorderSide.none)))),
    if (!widget.favoritesOnly)
     Padding(padding:const EdgeInsets.fromLTRB(14,4,14,10),child:Wrap(spacing:8,children:[
      for(final t in ['সব','হাদিস','উপদেশ'])
       ChoiceChip(label:Text(t),selected:!_onlyFavorites&&_type==t,onSelected:(_)=>_selectFilter(t),selectedColor:FatihaColors.mist,labelStyle:const TextStyle(color:FatihaColors.emerald,fontWeight:FontWeight.w600)),
      ChoiceChip(label:const Text('প্রিয়'),selected:_onlyFavorites,onSelected:(v)=>_selectFilter('সব',favorites:v),selectedColor:FatihaColors.mist,labelStyle:const TextStyle(color:FatihaColors.emerald,fontWeight:FontWeight.w600)),
     ])),
    Expanded(child:FutureBuilder<List<Map<String,Object?>>>(future:_future,builder:(context,snapshot){
     if(snapshot.connectionState==ConnectionState.waiting)return const Center(child:CircularProgressIndicator());
     if(snapshot.hasError)return const Center(child:Text('তথ্য লোড করা যায়নি। আবার চেষ্টা করুন।'));
     final rows=snapshot.data??[];
     if(rows.isEmpty)return Center(child:Text(widget.favoritesOnly||_onlyFavorites?'প্রিয় তালিকায় এখনো কিছু নেই।':'কোনো তথ্য পাওয়া যায়নি।'));
     return ListView.separated(
      padding: const EdgeInsets.fromLTRB(16,4,16,24),
      itemCount: rows.length,
      separatorBuilder: (_,__) => const SizedBox(height:10),
      itemBuilder: (context,index) {
       final item=rows[index];
       final favorite=(item['is_favorite'] as int)==1;
       return Card(
        child: InkWell(
         borderRadius: BorderRadius.circular(18),
         onTap: () async {
          await Navigator.push(context,MaterialPageRoute(builder: (_) => _HadithDetail(item:item)));
          _refresh();
         },
         child: Padding(
          padding: const EdgeInsets.all(15),
          child: Column(crossAxisAlignment:CrossAxisAlignment.start,children:[
           Row(children:[
            Container(padding:const EdgeInsets.symmetric(horizontal:10,vertical:5),decoration:BoxDecoration(color:FatihaColors.mist,borderRadius:BorderRadius.circular(20)),child:Text(item['type'] as String,style:const TextStyle(color:FatihaColors.emerald,fontSize:11,fontWeight:FontWeight.bold))),
            const SizedBox(width:8),
            Expanded(child:Text(item['category'] as String,style:const TextStyle(color:FatihaColors.muted,fontSize:11))),
            IconButton(visualDensity:VisualDensity.compact,onPressed:()=>_toggle(item),icon:Icon(favorite?Icons.bookmark:Icons.bookmark_border,color:FatihaColors.gold)),
            PopupMenuButton<String>(
             tooltip:'কনটেন্ট পরিচালনা',
             onSelected:(v){if(v=='edit')_editItem(item);if(v=='delete')_deleteItem(item);},
             itemBuilder:(_)=>const[
              PopupMenuItem(value:'edit',child:Text('সম্পাদনা')),
              PopupMenuItem(value:'delete',child:Text('মুছে ফেলুন')),
             ],
            ),
           ]),
           Text(item['title_bn'] as String,style:const TextStyle(fontSize:16,fontWeight:FontWeight.bold,color:FatihaColors.ink)),
           const SizedBox(height:10),
           Text(item['arabic_text'] as String,textAlign:TextAlign.right,textDirection:TextDirection.rtl,style:const TextStyle(fontSize:21,height:1.8,color:FatihaColors.emerald)),
           const SizedBox(height:8),
           Text(item['meaning_bn'] as String,maxLines:3,overflow:TextOverflow.ellipsis,style:const TextStyle(fontSize:13,height:1.55,color:FatihaColors.ink)),
           const SizedBox(height:10),
           Text('${item['source_reference']} • ${item['authenticity']}',style:const TextStyle(fontSize:10,color:FatihaColors.muted)),
          ]),
         ),
        ),
       );
      },
     );
    })),
  ]),
 );
}

}


class _HadithEditorDialog extends StatefulWidget {
 const _HadithEditorDialog({this.item});
 final Map<String,Object?>? item;
 @override State<_HadithEditorDialog> createState()=>_HadithEditorDialogState();
}
class _HadithEditorDialogState extends State<_HadithEditorDialog> {
 final _form=GlobalKey<FormState>();
 late final TextEditingController _category,_title,_arabic,_meaning,_lesson,_source,_grade,_url;
 String _type='হাদিস';
 @override void initState(){
  super.initState();
  final x=widget.item;
  _type=x?['type'] as String? ?? 'হাদিস';
  _category=TextEditingController(text:x?['category'] as String? ?? '');
  _title=TextEditingController(text:x?['title_bn'] as String? ?? '');
  _arabic=TextEditingController(text:x?['arabic_text'] as String? ?? '');
  _meaning=TextEditingController(text:x?['meaning_bn'] as String? ?? '');
  _lesson=TextEditingController(text:x?['explanation_bn'] as String? ?? '');
  _source=TextEditingController(text:x?['source_reference'] as String? ?? '');
  _grade=TextEditingController(text:x?['authenticity'] as String? ?? '');
  _url=TextEditingController(text:x?['source_url'] as String? ?? '');
 }
 @override void dispose(){
  for(final c in [_category,_title,_arabic,_meaning,_lesson,_source,_grade,_url]){c.dispose();}
  super.dispose();
 }
 Widget _field(String label,TextEditingController c,{int lines=1,bool required=true}){
  return Padding(padding:const EdgeInsets.only(bottom:10),child:TextFormField(
   controller:c,maxLines:lines,
   textDirection:identical(c,_arabic)?TextDirection.rtl:TextDirection.ltr,
   decoration:InputDecoration(labelText:label,border:const OutlineInputBorder()),
   validator:required?(v)=>(v==null||v.trim().isEmpty)?'এই ঘরটি পূরণ করুন':null:null,
  ));
 }
 @override Widget build(BuildContext context){
  return AlertDialog(
   title:Text(widget.item==null?'নতুন কনটেন্ট যোগ করুন':'কনটেন্ট সম্পাদনা'),
   content:SizedBox(width:460,child:Form(key:_form,child:SingleChildScrollView(child:Column(mainAxisSize:MainAxisSize.min,children:[
    DropdownButtonFormField<String>(
     value:_type,decoration:const InputDecoration(labelText:'ধরন',border:OutlineInputBorder()),
     items:const[
      DropdownMenuItem(value:'হাদিস',child:Text('হাদিস')),
      DropdownMenuItem(value:'উপদেশ',child:Text('উপদেশ')),
     ],
     onChanged:(v){if(v!=null)setState(()=>_type=v);},
    ),
    const SizedBox(height:10),
    _field('বিষয় / ক্যাটাগরি',_category),
    _field('শিরোনাম (বাংলা)',_title),
    _field('আরবি মূল পাঠ',_arabic,lines:3),
    _field('বাংলা অর্থ / অনুবাদ',_meaning,lines:3),
    _field('শিক্ষা ও ব্যাখ্যা',_lesson,lines:3),
    _field('উৎস / রেফারেন্স',_source),
    _field('মান / গ্রেড',_grade),
    _field('উৎসের লিংক (ঐচ্ছিক)',_url,required:false),
   ])))),
   actions:[
    TextButton(onPressed:()=>Navigator.pop(context),child:const Text('বাতিল')),
    FilledButton(onPressed:(){
     if(!_form.currentState!.validate())return;
     Navigator.pop(context,{
      'type':_type,'category':_category.text.trim(),'title_bn':_title.text.trim(),
      'arabic_text':_arabic.text.trim(),'meaning_bn':_meaning.text.trim(),
      'explanation_bn':_lesson.text.trim(),'source_reference':_source.text.trim(),
      'authenticity':_grade.text.trim(),'source_url':_url.text.trim(),
     });
    },child:Text(widget.item==null?'যোগ করুন':'সংরক্ষণ')),
   ],
  );
 }
}

class _HadithDetail extends StatelessWidget {
 const _HadithDetail({required this.item});
 final Map<String,Object?> item;

 @override
 Widget build(BuildContext context) {
  return Scaffold(
   appBar: AppBar(title:Text(item['type'] as String)),
   body: ListView(padding:const EdgeInsets.all(20),children:[
    Text(item['category'] as String,style:const TextStyle(color:FatihaColors.muted,fontSize:13)),
    const SizedBox(height:10),
    Text(item['title_bn'] as String,style:const TextStyle(fontSize:21,fontWeight:FontWeight.bold,color:FatihaColors.ink)),
    const SizedBox(height:22),
    Text(item['arabic_text'] as String,textAlign:TextAlign.center,textDirection:TextDirection.rtl,style:const TextStyle(fontSize:27,height:2,color:FatihaColors.emerald)),
    const SizedBox(height:22),
    const Text('বাংলা অর্থ',style:TextStyle(fontWeight:FontWeight.bold,color:FatihaColors.emerald)),
    const SizedBox(height:6),
    Text(item['meaning_bn'] as String,style:const TextStyle(fontSize:16,height:1.8,color:FatihaColors.ink)),
    const SizedBox(height:20),
    const Text('শিক্ষা ও উপদেশ',style:TextStyle(fontWeight:FontWeight.bold,color:FatihaColors.emerald)),
    const SizedBox(height:6),
    Text(item['explanation_bn'] as String,style:const TextStyle(fontSize:15,height:1.7,color:FatihaColors.ink)),
    const SizedBox(height:20),
    const Text('উৎস ও মান',style:TextStyle(fontWeight:FontWeight.bold,color:FatihaColors.emerald)),
    const SizedBox(height:6),
    Text('${item['source_reference']} • ${item['authenticity']}',style:const TextStyle(fontSize:14,color:FatihaColors.muted)),
    const SizedBox(height:8),
    SelectableText(item['source_url'] as String,style:const TextStyle(color:FatihaColors.emerald,decoration:TextDecoration.underline)),
   ]),
  );
 }
}

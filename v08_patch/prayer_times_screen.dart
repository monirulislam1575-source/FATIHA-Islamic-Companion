import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:geolocator/geolocator.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
import '../theme/app_theme.dart';

class PrayerTimesScreen extends StatefulWidget {
  const PrayerTimesScreen({super.key});
  @override
  State<PrayerTimesScreen> createState() => _PrayerTimesScreenState();
}

class _PrayerTimesScreenState extends State<PrayerTimesScreen> {
  static const Map<String, String> districts = {
    'ঢাকা':'Dhaka','গাজীপুর':'Gazipur','নারায়ণগঞ্জ':'Narayanganj','নরসিংদী':'Narsingdi','মুন্সিগঞ্জ':'Munshiganj','মানিকগঞ্জ':'Manikganj','মাদারীপুর':'Madaripur','শরীয়তপুর':'Shariatpur','গোপালগঞ্জ':'Gopalganj','ফরিদপুর':'Faridpur','রাজবাড়ী':'Rajbari','টাঙ্গাইল':'Tangail','কিশোরগঞ্জ':'Kishoreganj',
    'চট্টগ্রাম':'Chittagong','কক্সবাজার':"Cox's Bazar",'কুমিল্লা':'Comilla','ব্রাহ্মণবাড়িয়া':'Brahmanbaria','চাঁদপুর':'Chandpur','ফেনী':'Feni','নোয়াখালী':'Noakhali','লক্ষ্মীপুর':'Lakshmipur','রাঙামাটি':'Rangamati','খাগড়াছড়ি':'Khagrachhari','বান্দরবান':'Bandarban',
    'রাজশাহী':'Rajshahi','বগুড়া':'Bogra','পাবনা':'Pabna','সিরাজগঞ্জ':'Sirajganj','নাটোর':'Natore','নওগাঁ':'Naogaon','জয়পুরহাট':'Joypurhat','চাঁপাইনবাবগঞ্জ':'Chapainawabganj',
    'খুলনা':'Khulna','যশোর':'Jashore','সাতক্ষীরা':'Satkhira','বাগেরহাট':'Bagerhat','ঝিনাইদহ':'Jhenaidah','নড়াইল':'Narail','মাগুরা':'Magura','কুষ্টিয়া':'Kushtia','চুয়াডাঙ্গা':'Chuadanga','মেহেরপুর':'Meherpur',
    'বরিশাল':'Barisal','পটুয়াখালী':'Patuakhali','ভোলা':'Bhola','পিরোজপুর':'Pirojpur','ঝালকাঠি':'Jhalokati','বরগুনা':'Barguna',
    'সিলেট':'Sylhet','মৌলভীবাজার':'Moulvibazar','হবিগঞ্জ':'Habiganj','সুনামগঞ্জ':'Sunamganj',
    'রংপুর':'Rangpur','দিনাজপুর':'Dinajpur','কুড়িগ্রাম':'Kurigram','গাইবান্ধা':'Gaibandha','লালমনিরহাট':'Lalmonirhat','নীলফামারী':'Nilphamari','পঞ্চগড়':'Panchagarh','ঠাকুরগাঁও':'Thakurgaon',
    'ময়মনসিংহ':'Mymensingh','জামালপুর':'Jamalpur','শেরপুর':'Sherpur','নেত্রকোনা':'Netrokona',
  };
  static const prayers = [('ফজর','Fajr'),('সূর্যোদয়','Sunrise'),('যোহর','Dhuhr'),('আসর','Asr'),('মাগরিব','Maghrib'),('ইশা','Isha')];

  String district = 'ঢাকা';
  int school = 1;
  Map<String, String> times = {};
  String source = 'AlAdhan গণনাভিত্তিক সময়';
  String updated = '';
  String status = 'GPS দিয়ে অবস্থান শনাক্ত করুন অথবা জেলা নির্বাচন করুন।';
  bool loading = false;
  bool offline = false;

  @override
  void initState() { super.initState(); restoreCache(); }

  Future<void> restoreCache() async {
    final prefs = await SharedPreferences.getInstance();
    final raw = prefs.getString('v08_prayer_cache');
    if (raw == null || !mounted) return;
    try {
      final data = jsonDecode(raw) as Map<String, dynamic>;
      setState(() {
        district = data['district'] as String? ?? district;
        times = Map<String, String>.from(data['times'] as Map? ?? {});
        source = data['source'] as String? ?? source;
        updated = data['updated'] as String? ?? '';
        offline = true;
        status = 'অফলাইন: সর্বশেষ সংরক্ষিত সময় দেখানো হচ্ছে।';
      });
    } catch (_) {}
  }

  Future<void> loadGps() async {
    setState(() { loading = true; status = 'অবস্থান শনাক্ত করা হচ্ছে…'; });
    try {
      if (!await Geolocator.isLocationServiceEnabled()) {
        throw Exception('ফোনের Location/GPS চালু করুন, অথবা নিচে জেলা নির্বাচন করুন।');
      }
      var permission = await Geolocator.checkPermission();
      if (permission == LocationPermission.denied) permission = await Geolocator.requestPermission();
      if (permission == LocationPermission.denied || permission == LocationPermission.deniedForever) {
        throw Exception('অবস্থানের অনুমতি পাওয়া যায়নি। নিজে জেলা নির্বাচন করতে পারবেন।');
      }
      final position = await Geolocator.getCurrentPosition(
        locationSettings: const LocationSettings(accuracy: LocationAccuracy.medium, timeLimit: Duration(seconds: 15)),
      );
      await fetchTimes(lat: position.latitude, lon: position.longitude);
    } catch (e) {
      if (mounted) setState(() { loading = false; status = e.toString().replaceFirst('Exception: ', ''); });
    }
  }

  Future<void> loadDistrict() => fetchTimes(city: districts[district]!);

  Future<void> fetchTimes({String? city, double? lat, double? lon}) async {
    setState(() { loading = true; offline = false; status = 'নামাজের সময়সূচি আনা হচ্ছে…'; });
    try {
      final now = DateTime.now();
      final date = '\${now.day.toString().padLeft(2, '0')}-\${now.month.toString().padLeft(2, '0')}-\${now.year}';
      final uri = lat != null && lon != null
        ? Uri.https('api.aladhan.com', '/v1/timings/$date', {'latitude':'$lat','longitude':'$lon','method':'1','school':'$school'})
        : Uri.https('api.aladhan.com', '/v1/timingsByCity/$date', {'city':city!,'country':'Bangladesh','method':'1','school':'$school'});
      final response = await http.get(uri).timeout(const Duration(seconds: 18));
      if (response.statusCode != 200) throw Exception('সময় সার্ভার থেকে পাওয়া যায়নি (\${response.statusCode})।');
      final body = jsonDecode(response.body) as Map<String, dynamic>;
      if (body['code'] != 200) throw Exception('সময় গণনা করা যায়নি। পরে আবার চেষ্টা করুন।');
      final data = body['data'] as Map<String, dynamic>;
      final raw = data['timings'] as Map<String, dynamic>;
      final result = <String, String>{};
      for (final prayer in prayers) {
        final value = raw[prayer.$2]?.toString() ?? '';
        if (value.isNotEmpty) result[prayer.$2] = value.split(' ').first;
      }
      if (result.length != prayers.length) throw Exception('অসম্পূর্ণ সময়সূচি পাওয়া গেছে।');
      final meta = data['meta'] as Map<String, dynamic>?;
      final method = (meta?['method'] as Map<String, dynamic>?)?['name']?.toString() ?? 'Karachi calculation';
      final stamp = DateTime.now().toLocal().toString().substring(0, 16);
      final sourceText = 'AlAdhan API • $method • \${school == 1 ? 'হানাফি আসর' : 'শাফেয়ি আসর'}';
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString('v08_prayer_cache', jsonEncode({'district':district,'times':result,'source':sourceText,'updated':stamp}));
      if (!mounted) return;
      setState(() {
        times = result; source = sourceText; updated = stamp; offline = false; loading = false;
        status = lat != null ? 'ফোনের GPS অবস্থান অনুযায়ী সময়সূচি পাওয়া গেছে।' : '$district জেলা অনুযায়ী সময়সূচি পাওয়া গেছে।';
      });
    } catch (e) {
      if (mounted) setState(() {
        loading = false; offline = times.isNotEmpty;
        status = times.isNotEmpty ? 'ইন্টারনেট/সার্ভার সমস্যা—সর্বশেষ সংরক্ষিত সময় দেখানো হচ্ছে।' : e.toString().replaceFirst('Exception: ', '');
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final now = DateTime.now();
    final dateText = '\${now.day.toString().padLeft(2, '0')}/\${now.month.toString().padLeft(2, '0')}/\${now.year}';
    return Scaffold(
      appBar: AppBar(title: const Text('নামাজের সময়সূচি')),
      body: ListView(padding: const EdgeInsets.all(16), children: [
        Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(gradient: const LinearGradient(colors: [FatihaColors.emerald,FatihaColors.forest]), borderRadius: BorderRadius.circular(20)),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            const Text('আজকের নামাজের সময়', style: TextStyle(color:Colors.white,fontSize:20,fontWeight:FontWeight.bold)),
            const SizedBox(height:5), Text(dateText,style:const TextStyle(color:Colors.white70)),
            const SizedBox(height:12),
            SizedBox(width:double.infinity,child:OutlinedButton.icon(
              onPressed:loading?null:loadGps, icon:const Icon(Icons.my_location,color:Colors.white),
              label:const Text('GPS দিয়ে খুঁজুন',style:TextStyle(color:Colors.white)),
              style:OutlinedButton.styleFrom(side:const BorderSide(color:Colors.white70)),
            )),
          ]),
        ),
        const SizedBox(height:14),
        Card(child:Padding(padding:const EdgeInsets.all(14),child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[
          const Text('অথবা জেলা নির্বাচন করুন',style:TextStyle(fontWeight:FontWeight.bold,fontSize:16)),
          const SizedBox(height:8),
          DropdownButtonFormField<String>(
            value:district,isExpanded:true,
            decoration:const InputDecoration(labelText:'বাংলাদেশের ৬৪ জেলা',border:OutlineInputBorder()),
            items:districts.keys.map((name)=>DropdownMenuItem(value:name,child:Text(name))).toList(),
            onChanged:loading?null:(value){if(value!=null)setState(()=>district=value);},
          ),
          const SizedBox(height:8),
          DropdownButtonFormField<int>(
            value:school,decoration:const InputDecoration(labelText:'আসরের হিসাব পদ্ধতি',border:OutlineInputBorder()),
            items:const [DropdownMenuItem(value:1,child:Text('হানাফি')),DropdownMenuItem(value:0,child:Text('শাফেয়ি / স্ট্যান্ডার্ড'))],
            onChanged:loading?null:(value){if(value!=null)setState(()=>school=value);},
          ),
          const SizedBox(height:10),
          SizedBox(width:double.infinity,child:FilledButton.icon(onPressed:loading?null:loadDistrict,icon:const Icon(Icons.refresh),label:const Text('সময় দেখুন'))),
        ]))),
        const SizedBox(height:12),
        if(loading) const Center(child:Padding(padding:EdgeInsets.all(16),child:CircularProgressIndicator())),
        if(times.isNotEmpty) Card(child:Column(children:[
          for(var i=0;i<prayers.length;i++)...[
            ListTile(
              leading:Icon(i==1?Icons.wb_sunny_outlined:Icons.mosque,color:FatihaColors.forest),
              title:Text(prayers[i].$1,style:const TextStyle(fontWeight:FontWeight.w600)),
              trailing:Text(times[prayers[i].$2]??'--:--',style:const TextStyle(fontSize:18,fontWeight:FontWeight.bold,color:FatihaColors.emerald)),
            ),
            if(i!=prayers.length-1) const Divider(height:1,indent:16,endIndent:16),
          ],
        ])),
        const SizedBox(height:10),
        Container(
          padding:const EdgeInsets.all(12),
          decoration:BoxDecoration(color:FatihaColors.mist,borderRadius:BorderRadius.circular(14)),
          child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[
            Row(children:[
              Icon(offline?Icons.cloud_off:Icons.info_outline,color:offline?Colors.deepOrange:FatihaColors.forest,size:18),
              const SizedBox(width:7),Expanded(child:Text(status,style:const TextStyle(fontSize:12,fontWeight:FontWeight.w600))),
            ]),
            if(times.isNotEmpty)...[
              const SizedBox(height:7),Text('উৎস/পদ্ধতি: $source',style:const TextStyle(fontSize:11,color:FatihaColors.muted)),
              if(updated.isNotEmpty) Text('সর্বশেষ হালনাগাদ: $updated',style:const TextStyle(fontSize:11,color:FatihaColors.muted)),
            ],
            const SizedBox(height:7),
            const Text('দ্রষ্টব্য: এটি AlAdhan-এর গণনাভিত্তিক সময়; বাংলাদেশ ইসলামিক ফাউন্ডেশনের সরকারি সময়সূচি নয়। স্থানীয় মসজিদের সময়ের সঙ্গে সামান্য পার্থক্য হতে পারে।',style:TextStyle(fontSize:11,color:FatihaColors.muted)),
          ]),
        ),
      ]),
    );
  }
}

# ruff: noqa: E501
"""What `manage.py load_showcase` loads: the December 2026 visits and their press coverage.

Text only. The photos themselves are read from a folder on disk and are never in the repository.
Dates, programmes and attendee numbers come from the programme's training schedule. Files with a
GPS stamp printed on the picture are deliberately not listed, and a clipping that appears in more
than one folder is listed once.
"""

from datetime import date

from apps.library.models import ProgrammeType as P

WA = "WhatsApp Image 2026-12-"

# Newest first. `files`: the first is the homepage card's photo; up to three go on the timeline.
# Texts per language: (name, town, homepage caption, timeline title, venue, timeline note).
EVENTS = [
    {
        "key": "pvg-ghatkopar",
        "held_on": date(2026, 12, 15),
        "programme_type": P.FIRST_RESPONDER,
        "attendees": 118,
        "order": 10,
        "files": [
            f"PVG's Vidya Bhawan/{WA}15 at 1.54.06 PM (1).jpeg",
            f"PVG's Vidya Bhawan/{WA}15 at 1.54.07 PM.jpeg",
        ],
        "texts": {
            "en": (
                "Pune Vidyarthi Griha's College of Science and Technology",
                "Ghatkopar, Mumbai",
                "Students and teachers learning how to be the first person to help after a cyber fraud.",
                "First responder session at Pune Vidyarthi Griha",
                "Pune Vidyarthi Griha's College of Science and Technology, Ghatkopar (East), Mumbai",
                "Students and teachers joined us for a session on spotting online fraud and on what to do in the first hour when someone has been targeted.",
            ),
            "hi": (
                "पुणे विद्यार्थी गृह कॉलेज ऑफ साइंस एंड टेक्नोलॉजी",
                "घाटकोपर, मुंबई",
                "छात्रों और शिक्षकों ने सीखा कि साइबर ठगी के बाद सबसे पहले मदद कैसे करें।",
                "पुणे विद्यार्थी गृह में फर्स्ट रिस्पॉन्डर सत्र",
                "पुणे विद्यार्थी गृह कॉलेज ऑफ साइंस एंड टेक्नोलॉजी, घाटकोपर (पूर्व), मुंबई",
                "छात्र और शिक्षक हमारे साथ इस सत्र में शामिल हुए, जहाँ हमने बात की कि ऑनलाइन ठगी कैसे पहचानें और किसी के साथ ठगी होने पर पहले एक घंटे में क्या करें।",
            ),
            "mr": (
                "पुणे विद्यार्थी गृहाचे कॉलेज ऑफ सायन्स अँड टेक्नॉलॉजी",
                "घाटकोपर, मुंबई",
                "सायबर फसवणुकीनंतर सर्वात आधी मदत कशी करायची हे विद्यार्थी आणि शिक्षकांनी शिकून घेतले.",
                "पुणे विद्यार्थी गृहात फर्स्ट रिस्पॉन्डर सत्र",
                "पुणे विद्यार्थी गृहाचे कॉलेज ऑफ सायन्स अँड टेक्नॉलॉजी, घाटकोपर (पूर्व), मुंबई",
                "ऑनलाइन फसवणूक कशी ओळखावी आणि कोणाची फसवणूक झाल्यास पहिल्या तासात काय करावे, या सत्रात विद्यार्थी आणि शिक्षक आमच्यासोबत सहभागी झाले.",
            ),
            "gu": (
                "પુણે વિદ્યાર્થી ગૃહ કૉલેજ ઑફ સાયન્સ ઍન્ડ ટેક્નોલોજી",
                "ઘાટકોપર, મુંબઈ",
                "સાયબર છેતરપિંડી પછી સૌથી પહેલાં મદદ કેવી રીતે કરવી તે વિદ્યાર્થીઓ અને શિક્ષકોએ શીખ્યું.",
                "પુણે વિદ્યાર્થી ગૃહમાં ફર્સ્ટ રિસ્પોન્ડર સત્ર",
                "પુણે વિદ્યાર્થી ગૃહ કૉલેજ ઑફ સાયન્સ ઍન્ડ ટેક્નોલોજી, ઘાટકોપર (પૂર્વ), મુંબઈ",
                "ઑનલાઇન છેતરપિંડી કેવી રીતે ઓળખવી અને કોઈની સાથે છેતરપિંડી થાય તો પહેલા કલાકમાં શું કરવું, એ વિશેના સત્રમાં વિદ્યાર્થીઓ અને શિક્ષકો અમારી સાથે જોડાયા.",
            ),
        },
    },
    {
        "key": "shivshakti-kalamb",
        "held_on": date(2026, 12, 12),
        "programme_type": P.FIRST_RESPONDER,
        "attendees": None,
        "order": 20,
        "files": [
            f"Shivshakti/{WA}12 at 3.23.08 PM.jpeg",
            f"Shivshakti/{WA}12 at 3.23.21 PM.jpeg",
        ],
        "texts": {
            "en": (
                "Shivshakti Shikshan Sanstha",
                "Kalamb, Yavatmal",
                "An open-air session with the whole school sitting together in the yard.",
                "Awareness session at Shivshakti Shikshan Sanstha",
                "Shivshakti Shikshan Sanstha, Kalamb, District Yavatmal",
                "Out in the school yard, students and teachers talked with us about social media, fake links, online money fraud and keeping personal information private.",
            ),
            "hi": (
                "शिवशक्ति शिक्षण संस्था",
                "कळंब, यवतमाल",
                "खुले में हुआ सत्र, जिसमें पूरा स्कूल आँगन में एक साथ बैठा।",
                "शिवशक्ति शिक्षण संस्था में जागरूकता सत्र",
                "शिवशक्ति शिक्षण संस्था, कळंब, ज़िला यवतमाल",
                "स्कूल के आँगन में छात्रों और शिक्षकों ने हमारे साथ सोशल मीडिया, नकली लिंक, ऑनलाइन पैसों की ठगी और निजी जानकारी सुरक्षित रखने पर बात की।",
            ),
            "mr": (
                "शिवशक्ती शिक्षण संस्था",
                "कळंब, यवतमाळ",
                "मोकळ्या आवारात, संपूर्ण शाळा एकत्र बसलेली असताना झालेले सत्र.",
                "शिवशक्ती शिक्षण संस्थेत जनजागृती सत्र",
                "शिवशक्ती शिक्षण संस्था, कळंब, जिल्हा यवतमाळ",
                "शाळेच्या आवारात विद्यार्थी आणि शिक्षकांनी आमच्याशी सोशल मीडिया, बनावट लिंक, ऑनलाइन आर्थिक फसवणूक आणि वैयक्तिक माहिती जपण्याविषयी चर्चा केली.",
            ),
            "gu": (
                "શિવશક્તિ શિક્ષણ સંસ્થા",
                "કળંબ, યવતમાળ",
                "ખુલ્લામાં યોજાયેલું સત્ર, જેમાં આખી શાળા આંગણામાં સાથે બેઠી.",
                "શિવશક્તિ શિક્ષણ સંસ્થામાં જાગૃતિ સત્ર",
                "શિવશક્તિ શિક્ષણ સંસ્થા, કળંબ, જિલ્લો યવતમાળ",
                "શાળાના આંગણામાં વિદ્યાર્થીઓ અને શિક્ષકોએ અમારી સાથે સોશિયલ મીડિયા, નકલી લિંક, ઑનલાઇન નાણાંની છેતરપિંડી અને અંગત માહિતી સાચવવા વિશે વાત કરી.",
            ),
        },
    },
    {
        "key": "indira-seldoh",
        "held_on": date(2026, 12, 12),
        "programme_type": P.WORKSHOP,
        "attendees": None,
        "order": 40,
        "files": [
            f"Indira High School/{WA}12 at 12.02.26 PM.jpeg",
            f"Indira High School/{WA}12 at 12.02.30 PM (1).jpeg",
            f"Indira High School/{WA}12 at 12.02.33 PM (1).jpeg",
        ],
        "texts": {
            "en": (
                "Indira High School",
                "Seldoh, Wardha",
                "A village school, a full classroom and plenty of questions about staying safe online.",
                "Cyber security workshop at Indira High School",
                "Indira High School, Seldoh, Taluka Seloo, District Wardha",
                "A classroom workshop for students and teachers on everyday online risks and the simple habits that keep a phone and an account safe.",
            ),
            "hi": (
                "इंदिरा हाई स्कूल",
                "सेलडोह, वर्धा",
                "गाँव का स्कूल, भरी हुई कक्षा और ऑनलाइन सुरक्षित रहने पर ढेर सारे सवाल।",
                "इंदिरा हाई स्कूल में साइबर सुरक्षा कार्यशाला",
                "इंदिरा हाई स्कूल, सेलडोह, तालुका सेलू, ज़िला वर्धा",
                "छात्रों और शिक्षकों के लिए कक्षा में कार्यशाला: रोज़मर्रा के ऑनलाइन खतरे, और वे आसान आदतें जो फ़ोन और खाते को सुरक्षित रखती हैं।",
            ),
            "mr": (
                "इंदिरा हायस्कूल",
                "सेलडोह, वर्धा",
                "गावातली शाळा, भरलेला वर्ग आणि ऑनलाइन सुरक्षित राहण्याबद्दल भरपूर प्रश्न.",
                "इंदिरा हायस्कूलमध्ये सायबर सुरक्षा कार्यशाळा",
                "इंदिरा हायस्कूल, सेलडोह, तालुका सेलू, जिल्हा वर्धा",
                "विद्यार्थी आणि शिक्षकांसाठी वर्गातली कार्यशाळा: रोजचे ऑनलाइन धोके आणि फोन व खाते सुरक्षित ठेवणाऱ्या सोप्या सवयी.",
            ),
            "gu": (
                "ઇન્દિરા હાઈસ્કૂલ",
                "સેલડોહ, વર્ધા",
                "ગામની શાળા, ભરેલો વર્ગ અને ઑનલાઇન સુરક્ષિત રહેવા વિશે ઘણા પ્રશ્નો.",
                "ઇન્દિરા હાઈસ્કૂલમાં સાયબર સુરક્ષા કાર્યશાળા",
                "ઇન્દિરા હાઈસ્કૂલ, સેલડોહ, તાલુકો સેલૂ, જિલ્લો વર્ધા",
                "વિદ્યાર્થીઓ અને શિક્ષકો માટે વર્ગખંડમાં કાર્યશાળા: રોજિંદા ઑનલાઇન જોખમો અને ફોન તથા ખાતાને સુરક્ષિત રાખતી સહેલી ટેવો.",
            ),
        },
    },
    {
        "key": "ramtek-police",
        "held_on": date(2026, 12, 11),
        "programme_type": P.MASTER_TRAINER,
        "attendees": 54,
        "order": 60,
        "files": [
            f"Ramtek Police Station/{WA}11 at 6.08.33 PM.jpeg",
            f"Ramtek Police Station/{WA}11 at 6.08.32 PM.jpeg",
        ],
        "texts": {
            "en": (
                "Ramtek Police Station",
                "Ramtek, Nagpur",
                "A train-the-trainer session with the officers people turn to first.",
                "Master the Trainer at Ramtek Police Station",
                "Ramtek Police Station, Ramtek, District Nagpur",
                "Police personnel and local representatives worked through common cyber fraud patterns, the 1930 helpline and reporting, so they can pass this on in their own areas.",
            ),
            "hi": (
                "रामटेक पुलिस थाना",
                "रामटेक, नागपुर",
                "उन अधिकारियों के साथ प्रशिक्षक-प्रशिक्षण, जिनके पास लोग सबसे पहले पहुँचते हैं।",
                "रामटेक पुलिस थाने में मास्टर द ट्रेनर",
                "रामटेक पुलिस थाना, रामटेक, ज़िला नागपुर",
                "पुलिसकर्मियों और स्थानीय प्रतिनिधियों ने साइबर ठगी के आम तरीके, 1930 हेल्पलाइन और शिकायत दर्ज करना समझा, ताकि वे इसे अपने इलाकों में आगे सिखा सकें।",
            ),
            "mr": (
                "रामटेक पोलीस ठाणे",
                "रामटेक, नागपूर",
                "लोक सर्वात आधी ज्यांच्याकडे जातात, त्या पोलिसांसोबत प्रशिक्षक-प्रशिक्षण.",
                "रामटेक पोलीस ठाण्यात मास्टर द ट्रेनर",
                "रामटेक पोलीस ठाणे, रामटेक, जिल्हा नागपूर",
                "पोलीस कर्मचारी आणि स्थानिक प्रतिनिधींनी सायबर फसवणुकीचे नेहमीचे प्रकार, 1930 हेल्पलाइन आणि तक्रार नोंदवणे समजून घेतले, जेणेकरून ते आपल्या भागात हे पुढे शिकवू शकतील.",
            ),
            "gu": (
                "રામટેક પોલીસ સ્ટેશન",
                "રામટેક, નાગપુર",
                "લોકો સૌથી પહેલાં જેમની પાસે જાય છે, તે પોલીસ સાથે ટ્રેનર તાલીમ.",
                "રામટેક પોલીસ સ્ટેશનમાં માસ્ટર ધ ટ્રેનર",
                "રામટેક પોલીસ સ્ટેશન, રામટેક, જિલ્લો નાગપુર",
                "પોલીસ કર્મચારીઓ અને સ્થાનિક પ્રતિનિધિઓએ સાયબર છેતરપિંડીની સામાન્ય રીતો, 1930 હેલ્પલાઇન અને ફરિયાદ નોંધાવવા વિશે સમજ્યું, જેથી તેઓ પોતાના વિસ્તારમાં આ આગળ શીખવી શકે.",
            ),
        },
    },
    {
        "key": "nagpur-colleges",
        "held_on": date(2026, 12, 10),
        "programme_type": P.FIRST_RESPONDER,
        "attendees": 254,
        "order": 90,
        "files": [
            f"Nagpur Schools And Colleges/{WA}11 at 12.45.37 PM (1).jpeg",
            f"Nagpur Schools And Colleges/{WA}11 at 12.53.09 PM (1).jpeg",
            f"Nagpur Schools And Colleges/{WA}11 at 12.45.38 PM (1).jpeg",
        ],
        "texts": {
            "en": (
                "Nagpur schools and colleges",
                "Nagpur",
                "Three institutions, one hall: students, teachers and working professionals together.",
                "First responder programme for Nagpur schools and colleges",
                "Abhinav Institute, Bhartiya (BITCON) Private ITI and Nandanwan Jr College, Nagpur",
                "Students and teachers from three Nagpur institutions, along with working professionals, came together for a session on recognising cyber fraud and helping someone who has been hit by it.",
            ),
            "hi": (
                "नागपुर के स्कूल और कॉलेज",
                "नागपुर",
                "तीन संस्थान, एक हॉल: छात्र, शिक्षक और कामकाजी लोग एक साथ।",
                "नागपुर के स्कूलों और कॉलेजों के लिए फर्स्ट रिस्पॉन्डर कार्यक्रम",
                "अभिनव इंस्टीट्यूट, भारतीय (BITCON) प्राइवेट आईटीआई और नंदनवन जूनियर कॉलेज, नागपुर",
                "नागपुर के तीन संस्थानों के छात्र और शिक्षक, कामकाजी लोगों के साथ, इस सत्र में आए जहाँ हमने साइबर ठगी पहचानने और इसके शिकार व्यक्ति की मदद करने पर बात की।",
            ),
            "mr": (
                "नागपूरमधील शाळा आणि महाविद्यालये",
                "नागपूर",
                "तीन संस्था, एक सभागृह: विद्यार्थी, शिक्षक आणि नोकरदार एकत्र.",
                "नागपूरच्या शाळा आणि महाविद्यालयांसाठी फर्स्ट रिस्पॉन्डर कार्यक्रम",
                "अभिनव इन्स्टिट्यूट, भारतीय (BITCON) खासगी आयटीआय आणि नंदनवन ज्युनिअर कॉलेज, नागपूर",
                "नागपूरमधील तीन संस्थांचे विद्यार्थी आणि शिक्षक, नोकरदारांसह, सायबर फसवणूक ओळखणे आणि फसवणूक झालेल्या व्यक्तीला मदत करणे या विषयावरील सत्रासाठी एकत्र आले.",
            ),
            "gu": (
                "નાગપુરની શાળાઓ અને કૉલેજો",
                "નાગપુર",
                "ત્રણ સંસ્થાઓ, એક હૉલ: વિદ્યાર્થીઓ, શિક્ષકો અને નોકરિયાતો સાથે મળીને.",
                "નાગપુરની શાળાઓ અને કૉલેજો માટે ફર્સ્ટ રિસ્પોન્ડર કાર્યક્રમ",
                "અભિનવ ઇન્સ્ટિટ્યૂટ, ભારતીય (BITCON) પ્રાઇવેટ આઈટીઆઈ અને નંદનવન જુનિયર કૉલેજ, નાગપુર",
                "નાગપુરની ત્રણ સંસ્થાઓના વિદ્યાર્થીઓ અને શિક્ષકો, નોકરિયાત લોકો સાથે, સાયબર છેતરપિંડી ઓળખવા અને તેનો ભોગ બનેલી વ્યક્તિને મદદ કરવા વિશેના સત્ર માટે ભેગા થયા.",
            ),
        },
    },
    {
        "key": "shriram-ramtek",
        "held_on": date(2026, 12, 9),
        "programme_type": P.WORKSHOP,
        "attendees": None,
        "order": 100,
        "files": [
            f"Shriram Vidyalay Ramtek/{WA}10 at 5.35.22 PM (1).jpeg",
            f"Shriram Vidyalay Ramtek/{WA}10 at 5.25.08 PM.jpeg",
            f"Shriram Vidyalay Ramtek/{WA}10 at 5.25.11 PM.jpeg",
        ],
        "texts": {
            "en": (
                "Shriram Vidyalaya",
                "Ramtek, Nagpur",
                "Students gathered in the school courtyard to talk about life online.",
                "Cyber security workshop at Shriram Vidyalaya",
                "Shriram Vidyalaya, Ramtek, District Nagpur",
                "An awareness workshop in the school courtyard for students and teachers, on safe use of phones, social media and online payments.",
            ),
            "hi": (
                "श्रीराम विद्यालय",
                "रामटेक, नागपुर",
                "ऑनलाइन दुनिया पर बात करने के लिए छात्र स्कूल के आँगन में जुटे।",
                "श्रीराम विद्यालय में साइबर सुरक्षा कार्यशाला",
                "श्रीराम विद्यालय, रामटेक, ज़िला नागपुर",
                "छात्रों और शिक्षकों के लिए स्कूल के आँगन में जागरूकता कार्यशाला: फ़ोन, सोशल मीडिया और ऑनलाइन भुगतान का सुरक्षित इस्तेमाल।",
            ),
            "mr": (
                "श्रीराम विद्यालय",
                "रामटेक, नागपूर",
                "ऑनलाइन जगाबद्दल बोलण्यासाठी विद्यार्थी शाळेच्या अंगणात जमले.",
                "श्रीराम विद्यालयात सायबर सुरक्षा कार्यशाळा",
                "श्रीराम विद्यालय, रामटेक, जिल्हा नागपूर",
                "विद्यार्थी आणि शिक्षकांसाठी शाळेच्या अंगणात जनजागृती कार्यशाळा: फोन, सोशल मीडिया आणि ऑनलाइन पेमेंटचा सुरक्षित वापर.",
            ),
            "gu": (
                "શ્રીરામ વિદ્યાલય",
                "રામટેક, નાગપુર",
                "ઑનલાઇન દુનિયા વિશે વાત કરવા વિદ્યાર્થીઓ શાળાના આંગણામાં ભેગા થયા.",
                "શ્રીરામ વિદ્યાલયમાં સાયબર સુરક્ષા કાર્યશાળા",
                "શ્રીરામ વિદ્યાલય, રામટેક, જિલ્લો નાગપુર",
                "વિદ્યાર્થીઓ અને શિક્ષકો માટે શાળાના આંગણામાં જાગૃતિ કાર્યશાળા: ફોન, સોશિયલ મીડિયા અને ઑનલાઇન પેમેન્ટનો સુરક્ષિત ઉપયોગ.",
            ),
        },
    },
    {
        "key": "ramji-mahajan-ramtek",
        "held_on": date(2026, 12, 8),
        "programme_type": P.FIRST_RESPONDER,
        "attendees": 72,
        "order": 110,
        "files": [
            f"Ramji Mahajan/{WA}13 at 9.28.03 PM.jpeg",
            f"Ramji Mahajan/{WA}10 at 5.25.14 PM (1).jpeg",
        ],
        "texts": {
            "en": (
                "Ramji Mahajan Deshmukh N.P. Vidyalaya",
                "Ramtek, Nagpur",
                "Sitting with students in their own activity room, talking through how scams begin.",
                "First responder session at Ramji Mahajan Deshmukh N.P. Vidyalaya",
                "Ramji Mahajan Deshmukh N.P. Vidyalaya, Ramtek, District Nagpur",
                "Students and teachers learned how online scams usually begin, what never to share, and whom to call when something goes wrong.",
            ),
            "hi": (
                "रामजी महाजन देशमुख न.प. विद्यालय",
                "रामटेक, नागपुर",
                "छात्रों के साथ उन्हीं के एक्टिविटी रूम में, इस पर बातचीत कि ठगी की शुरुआत कैसे होती है।",
                "रामजी महाजन देशमुख न.प. विद्यालय में फर्स्ट रिस्पॉन्डर सत्र",
                "रामजी महाजन देशमुख न.प. विद्यालय, रामटेक, ज़िला नागपुर",
                "छात्रों और शिक्षकों ने सीखा कि ऑनलाइन ठगी आम तौर पर कैसे शुरू होती है, क्या कभी साझा नहीं करना चाहिए, और कुछ गड़बड़ हो तो किसे फ़ोन करें।",
            ),
            "mr": (
                "रामजी महाजन देशमुख न.प. विद्यालय",
                "रामटेक, नागपूर",
                "विद्यार्थ्यांसोबत त्यांच्याच उपक्रम खोलीत, फसवणुकीची सुरुवात कशी होते यावर गप्पा.",
                "रामजी महाजन देशमुख न.प. विद्यालयात फर्स्ट रिस्पॉन्डर सत्र",
                "रामजी महाजन देशमुख न.प. विद्यालय, रामटेक, जिल्हा नागपूर",
                "ऑनलाइन फसवणूक सहसा कशी सुरू होते, काय कधीही शेअर करू नये आणि काही चुकीचे घडल्यास कोणाला फोन करावा, हे विद्यार्थी आणि शिक्षकांनी शिकून घेतले.",
            ),
            "gu": (
                "રામજી મહાજન દેશમુખ ન.પ. વિદ્યાલય",
                "રામટેક, નાગપુર",
                "વિદ્યાર્થીઓ સાથે તેમના જ ઍક્ટિવિટી રૂમમાં, છેતરપિંડી કેવી રીતે શરૂ થાય છે તેની વાત.",
                "રામજી મહાજન દેશમુખ ન.પ. વિદ્યાલયમાં ફર્સ્ટ રિસ્પોન્ડર સત્ર",
                "રામજી મહાજન દેશમુખ ન.પ. વિદ્યાલય, રામટેક, જિલ્લો નાગપુર",
                "ઑનલાઇન છેતરપિંડી સામાન્ય રીતે કેવી રીતે શરૂ થાય છે, શું ક્યારેય શેર ન કરવું અને કંઈ ખોટું થાય તો કોને ફોન કરવો, તે વિદ્યાર્થીઓ અને શિક્ષકોએ શીખ્યું.",
            ),
        },
    },
    {
        "key": "dnyandeep-ramtek",
        "held_on": date(2026, 12, 7),
        "programme_type": P.FIRST_RESPONDER,
        "attendees": 68,
        "order": 120,
        "files": [
            f"Dyandeep Convent/{WA}10 at 5.35.24 PM.jpeg",
            f"Dyandeep Convent/{WA}10 at 5.49.07 PM (2).jpeg",
        ],
        "texts": {
            "en": (
                "Dnyandeep Convent & Junior College of Science",
                "Ramtek, Nagpur",
                "Junior college students taking on the role of first responder for their families.",
                "First responder session at Dnyandeep Convent",
                "Dnyandeep Convent & Junior College of Science, Ramtek, District Nagpur",
                "Students and teachers joined a session on the fraud calls, messages and links that reach families every week, and how a young person at home can help.",
            ),
            "hi": (
                "ज्ञानदीप कॉन्वेंट एंड जूनियर कॉलेज ऑफ साइंस",
                "रामटेक, नागपुर",
                "जूनियर कॉलेज के छात्र, जो अपने परिवार के फर्स्ट रिस्पॉन्डर बनना सीख रहे हैं।",
                "ज्ञानदीप कॉन्वेंट में फर्स्ट रिस्पॉन्डर सत्र",
                "ज्ञानदीप कॉन्वेंट एंड जूनियर कॉलेज ऑफ साइंस, रामटेक, ज़िला नागपुर",
                "छात्रों और शिक्षकों ने उन ठगी भरे फ़ोन, संदेशों और लिंक पर बात की जो हर हफ़्ते परिवारों तक पहुँचते हैं, और इस पर कि घर का एक युवा कैसे मदद कर सकता है।",
            ),
            "mr": (
                "ज्ञानदीप कॉन्व्हेंट अँड ज्युनिअर कॉलेज ऑफ सायन्स",
                "रामटेक, नागपूर",
                "आपल्या कुटुंबासाठी फर्स्ट रिस्पॉन्डर व्हायला शिकणारे ज्युनिअर कॉलेजचे विद्यार्थी.",
                "ज्ञानदीप कॉन्व्हेंटमध्ये फर्स्ट रिस्पॉन्डर सत्र",
                "ज्ञानदीप कॉन्व्हेंट अँड ज्युनिअर कॉलेज ऑफ सायन्स, रामटेक, जिल्हा नागपूर",
                "दर आठवड्याला कुटुंबांपर्यंत पोहोचणारे फसवे फोन, संदेश आणि लिंक, आणि घरातली तरुण व्यक्ती कशी मदत करू शकते, यावरील सत्रात विद्यार्थी आणि शिक्षक सहभागी झाले.",
            ),
            "gu": (
                "જ્ઞાનદીપ કોન્વેન્ટ ઍન્ડ જુનિયર કૉલેજ ઑફ સાયન્સ",
                "રામટેક, નાગપુર",
                "પોતાના પરિવાર માટે ફર્સ્ટ રિસ્પોન્ડર બનવાનું શીખતા જુનિયર કૉલેજના વિદ્યાર્થીઓ.",
                "જ્ઞાનદીપ કોન્વેન્ટમાં ફર્સ્ટ રિસ્પોન્ડર સત્ર",
                "જ્ઞાનદીપ કોન્વેન્ટ ઍન્ડ જુનિયર કૉલેજ ઑફ સાયન્સ, રામટેક, જિલ્લો નાગપુર",
                "દર અઠવાડિયે પરિવારો સુધી પહોંચતા છેતરામણા ફોન, સંદેશા અને લિંક, અને ઘરની યુવાન વ્યક્તિ કેવી રીતે મદદ કરી શકે, તે વિશેના સત્રમાં વિદ્યાર્થીઓ અને શિક્ષકો જોડાયા.",
            ),
        },
    },
]

# Texts per language: (newspaper, town, caption).
PRESS = [
    {
        "key": "press-deshonnati-yavatmal",
        "held_on": date(2026, 12, 14),
        "order": 30,
        "file": f"Shivshakti/{WA}14 at 10.50.03 PM.jpeg",
        "texts": {
            "en": (
                "Deshonnati",
                "Yavatmal",
                "On the awareness programme at Shivshakti Vidyalaya, Kalamb.",
            ),
            "hi": ("देशोन्नती", "यवतमाल", "कळंब के शिवशक्ति विद्यालय में हुए जागरूकता कार्यक्रम पर।"),
            "mr": ("देशोन्नती", "यवतमाळ", "कळंबच्या शिवशक्ती विद्यालयातील जनजागृती कार्यक्रमाविषयी."),
            "gu": ("દેશોન્નતી", "યવતમાળ", "કળંબના શિવશક્તિ વિદ્યાલયમાં થયેલા જાગૃતિ કાર્યક્રમ વિશે."),
        },
    },
    {
        "key": "press-punya-nagari",
        "held_on": None,
        "order": 45,
        "file": f"News_paper/{WA}14 at 10.55.46 AM.jpeg",
        "texts": {
            "en": (
                "Punya Nagari",
                "Kalamb",
                "Cyber security awareness for students at Shivshakti Vidyalaya.",
            ),
            "hi": ("पुण्य नगरी", "कळंब", "शिवशक्ति विद्यालय के छात्रों के लिए साइबर सुरक्षा जागरूकता।"),
            "mr": ("पुण्य नगरी", "कळंब", "शिवशक्ती विद्यालयातील विद्यार्थ्यांसाठी सायबर सुरक्षा जनजागृती."),
            "gu": ("પુણ્ય નગરી", "કળંબ", "શિવશક્તિ વિદ્યાલયના વિદ્યાર્થીઓ માટે સાયબર સુરક્ષા જાગૃતિ."),
        },
    },
    {
        "key": "press-lokmat",
        "held_on": date(2026, 12, 14),
        "order": 50,
        "file": f"News_paper/{WA}14 at 11.08.55 PM.jpeg",
        "texts": {
            "en": (
                "Lokmat",
                "Yavatmal",
                "A report on the cyber security awareness programme in Kalamb.",
            ),
            "hi": ("लोकमत", "यवतमाल", "कळंब में हुए साइबर सुरक्षा जागरूकता कार्यक्रम की खबर।"),
            "mr": ("लोकमत", "यवतमाळ", "कळंबमधील सायबर सुरक्षा जनजागृती कार्यक्रमाची बातमी."),
            "gu": ("લોકમત", "યવતમાળ", "કળંબમાં થયેલા સાયબર સુરક્ષા જાગૃતિ કાર્યક્રમના સમાચાર."),
        },
    },
    {
        "key": "press-deshonnati-nagpur",
        "held_on": date(2026, 12, 16),
        "order": 70,
        "file": f"News_paper/{WA}16 at 1.24.16 PM.jpeg",
        "texts": {
            "en": ("Deshonnati", "Nagpur", "On the drive against cyber crime with Ramtek police."),
            "hi": ("देशोन्नती", "नागपुर", "रामटेक पुलिस के साथ साइबर अपराध के ख़िलाफ़ अभियान पर।"),
            "mr": ("देशोन्नती", "नागपूर", "रामटेक पोलिसांसोबतच्या सायबर गुन्हेविरोधी मोहिमेविषयी."),
            "gu": ("દેશોન્નતી", "નાગપુર", "રામટેક પોલીસ સાથે સાયબર ગુના વિરુદ્ધની ઝુંબેશ વિશે."),
        },
    },
    {
        "key": "press-navarashtra-nirman",
        "held_on": None,
        "order": 80,
        "file": "News_paper/news.jpeg",
        "texts": {
            "en": (
                "Navarashtra Nirman",
                "Ramtek",
                "On the cyber security awareness workshop at Ramtek.",
            ),
            "hi": ("नवराष्ट्र निर्माण", "रामटेक", "रामटेक में हुई साइबर सुरक्षा जागरूकता कार्यशाला पर।"),
            "mr": ("नवराष्ट्र निर्माण", "रामटेक", "रामटेकमधील सायबर सुरक्षा जनजागृती कार्यशाळेविषयी."),
            "gu": ("નવરાષ્ટ્ર નિર્માણ", "રામટેક", "રામટેકમાં થયેલી સાયબર સુરક્ષા જાગૃતિ કાર્યશાળા વિશે."),
        },
    },
]

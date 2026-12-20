"""All the words shown on the website, in English, Hindi and Marathi.

app.py looks words up here with tr("key", lang). To change a translation, edit it here only.
"""

LANGS = {"English": "en", "हिंदी": "hi", "मराठी": "mr"}

TEXT = {
    "title": {"en": "Mumbai Air", "hi": "मुंबई की हवा", "mr": "मुंबईची हवा"},
    "tagline": {"en": "72-hour PM2.5 forecast for 6 stations",
                "hi": "6 स्टेशनों के लिए 72 घंटे का PM2.5 पूर्वानुमान",
                "mr": "6 स्थानकांसाठी 72 तासांचा PM2.5 अंदाज"},
    "latest": {"en": "Latest reading {t} IST", "hi": "ताज़ा रीडिंग {t} IST", "mr": "नवीनतम नोंद {t} IST"},
    "live": {"en": "Live", "hi": "लाइव", "mr": "लाइव्ह"},
    "hero_title": {"en": "Mumbai's air,<br>72 hours ahead.", "hi": "मुंबई की हवा,<br>72 घंटे पहले।",
                   "mr": "मुंबईची हवा,<br>72 तास आधी."},
    "hero_sub": {"en": "Live PM2.5 readings from 6 stations and a forecast for the next 3 days, updated every hour.",
                 "hi": "6 स्टेशनों से लाइव PM2.5 रीडिंग और अगले 3 दिनों का पूर्वानुमान, हर घंटे अपडेट।",
                 "mr": "6 स्थानकांवरील लाइव्ह PM2.5 नोंदी आणि पुढील 3 दिवसांचा अंदाज, दर तासाला अपडेट."},
    "no_readings": {"en": "No recent readings for {s}.", "hi": "{s} की कोई हालिया रीडिंग नहीं है।",
                    "mr": "{s} साठी अलीकडील नोंद नाही."},
    "pm_at": {"en": "PM2.5 at {s} · {t}", "hi": "{s} में PM2.5 · {t}", "mr": "{s} येथे PM2.5 · {t}"},
    "stale": {"en": "{s} hasn't reported for {h} hours, so this starts from older data.",
              "hi": "{s} ने {h} घंटों से रिपोर्ट नहीं किया है, इसलिए यह पुराने डेटा से शुरू होता है।",
              "mr": "{s} कडून {h} तासांपासून नोंद आलेली नाही, त्यामुळे हा अंदाज जुन्या डेटावरून सुरू होतो."},
    "in6": {"en": "In 6 hours", "hi": "6 घंटे में", "mr": "6 तासांत"},
    "tomorrow": {"en": "Tomorrow", "hi": "कल", "mr": "उद्या"},
    "in3d": {"en": "In 3 days", "hi": "3 दिन में", "mr": "3 दिवसांत"},
    "likely": {"en": "likely {a}–{b}", "hi": "संभावित {a}–{b}", "mr": "शक्यता {a}–{b}"},
    "trend_rise": {
        "en": "Over the next day, PM2.5 at {s} is expected to <b>rise</b>, peaking around <b>{v}</b> near {t}.",
        "hi": "अगले 24 घंटों में {s} में PM2.5 <b>बढ़ने</b> की संभावना है, {t} के आसपास लगभग <b>{v}</b> तक।",
        "mr": "पुढील 24 तासांत {s} येथे PM2.5 <b>वाढण्याची</b> शक्यता आहे, {t} च्या सुमारास सुमारे <b>{v}</b> पर्यंत."},
    "trend_down": {
        "en": "Over the next day, PM2.5 at {s} is expected to <b>improve</b>, dropping to around <b>{v}</b> near {t}.",
        "hi": "अगले 24 घंटों में {s} की हवा <b>बेहतर</b> होने की संभावना है, {t} के आसपास PM2.5 लगभग <b>{v}</b> तक घटेगा।",
        "mr": "पुढील 24 तासांत {s} येथील हवा <b>सुधारण्याची</b> शक्यता आहे, {t} च्या सुमारास PM2.5 सुमारे <b>{v}</b> पर्यंत कमी होईल."},
    "trend_same": {
        "en": "Over the next day, PM2.5 at {s} is expected to <b>stay about the same</b>, around <b>{v}</b>.",
        "hi": "अगले 24 घंटों में {s} में PM2.5 <b>लगभग वैसा ही</b> रहने की संभावना है, करीब <b>{v}</b>।",
        "mr": "पुढील 24 तासांत {s} येथे PM2.5 <b>जवळपास तसाच</b> राहण्याची शक्यता आहे, सुमारे <b>{v}</b>."},
    "chart_title": {"en": "Next 72 hours at {s}", "hi": "{s} में अगले 72 घंटे", "mr": "{s} येथे पुढील 72 तास"},
    "chart_sub": {
        "en": "Line = best guess · shaded band = likely range (real value lands inside about 8 times in 10)",
        "hi": "रेखा = सबसे संभावित अनुमान · छायांकित पट्टी = संभावित दायरा (असली मान लगभग 10 में से 8 बार इसके अंदर रहता है)",
        "mr": "रेषा = सर्वात संभाव्य अंदाज · छायांकित पट्टा = संभाव्य मर्यादा (खरी नोंद साधारण 10 पैकी 8 वेळा यात येते)"},
    "tt_time": {"en": "Time", "hi": "समय", "mr": "वेळ"},
    "tt_best": {"en": "Best guess", "hi": "अनुमान", "mr": "अंदाज"},
    "tt_low": {"en": "Low", "hi": "न्यूनतम", "mr": "किमान"},
    "tt_high": {"en": "High", "hi": "अधिकतम", "mr": "कमाल"},
    "all_stations": {"en": "All stations", "hi": "सभी स्टेशन", "mr": "सर्व स्थानके"},
    "acc_title": {"en": "How accurate has it been?", "hi": "यह कितना सटीक रहा है?", "mr": "हा अंदाज किती अचूक ठरला?"},
    "acc_none": {"en": "No forecasts have come due yet. Check back in a few hours.",
                 "hi": "अभी तक किसी पूर्वानुमान का समय नहीं आया है। कुछ घंटों बाद फिर देखें।",
                 "mr": "अजून कोणत्याही अंदाजाची वेळ आलेली नाही. काही तासांनी पुन्हा पहा."},
    "acc_intro": {
        "en": "Every forecast is saved, and when that hour arrives we compare it with the real reading. "
              "<b>Typical miss</b> is how far off the forecast was on average. <b>Inside the range</b> is how often "
              "the real value landed in the shaded band (the aim is 8 in 10). So far {n} forecasts have been checked.",
        "hi": "हर पूर्वानुमान सहेजा जाता है, और वह घंटा आने पर उसकी असली रीडिंग से तुलना की जाती है। "
              "<b>औसत चूक</b> बताती है कि पूर्वानुमान औसतन कितना गलत था। <b>दायरे के अंदर</b> बताता है कि असली मान "
              "कितनी बार छायांकित पट्टी में आया (लक्ष्य 10 में से 8)। अब तक {n} पूर्वानुमान जाँचे गए हैं।",
        "mr": "प्रत्येक अंदाज जतन केला जातो आणि ती वेळ आल्यावर खऱ्या नोंदीशी तुलना केली जाते. "
              "<b>सरासरी चूक</b> म्हणजे अंदाज सरासरी किती चुकला. <b>मर्यादेत</b> म्हणजे खरी नोंद किती वेळा "
              "छायांकित पट्ट्यात आली (लक्ष्य 10 पैकी 8). आतापर्यंत {n} अंदाज तपासले आहेत."},
    "hour1": {"en": "1 hour ahead", "hi": "1 घंटा आगे", "mr": "1 तास पुढे"},
    "hours": {"en": "{h} hours ahead", "hi": "{h} घंटे आगे", "mr": "{h} तास पुढे"},
    "day1": {"en": "1 day ahead", "hi": "1 दिन आगे", "mr": "1 दिवस पुढे"},
    "days": {"en": "{d} days ahead", "hi": "{d} दिन आगे", "mr": "{d} दिवस पुढे"},
    "typical_miss": {"en": "typical miss", "hi": "औसत चूक", "mr": "सरासरी चूक"},
    "inside": {"en": "<b>{k} in 10</b> inside the range", "hi": "<b>10 में से {k}</b> बार दायरे के अंदर",
               "mr": "<b>10 पैकी {k}</b> वेळा मर्यादेत"},
    "checked": {"en": "{n} forecasts checked", "hi": "{n} पूर्वानुमान जाँचे गए", "mr": "{n} अंदाज तपासले"},
    "how": {
        "en": "<b>How it works.</b> Every hour we fetch the latest PM2.5 readings (OpenAQ, CPCB/MPCB stations) and the "
              "weather and CAMS air-quality forecasts (Open-Meteo). A LightGBM model per horizon predicts how PM2.5 "
              "will change, and calibrated range models give the likely band. On Jun–Nov 2026 it beat simple rules by 6–16%.",
        "hi": "<b>यह कैसे काम करता है।</b> हर घंटे हम ताज़ा PM2.5 रीडिंग (OpenAQ, CPCB/MPCB स्टेशन) और मौसम व CAMS "
              "वायु-गुणवत्ता पूर्वानुमान (Open-Meteo) लेते हैं। हर समय-अवधि के लिए एक LightGBM मॉडल अनुमान लगाता है कि "
              "PM2.5 कैसे बदलेगा, और कैलिब्रेटेड मॉडल संभावित दायरा देते हैं। जून–नवंबर 2026 में यह सरल नियमों से 6–16% बेहतर रहा।",
        "mr": "<b>हे कसे काम करते.</b> दर तासाला आम्ही नवीनतम PM2.5 नोंदी (OpenAQ, CPCB/MPCB स्थानके) आणि हवामान व CAMS "
              "हवा-गुणवत्ता अंदाज (Open-Meteo) घेतो. प्रत्येक कालावधीसाठी एक LightGBM मॉडेल PM2.5 कसा बदलेल याचा अंदाज "
              "लावते, आणि कॅलिब्रेट केलेली मॉडेल्स संभाव्य मर्यादा देतात. जून–नोव्हेंबर 2026 मध्ये ते साध्या नियमांपेक्षा 6–16% चांगले ठरले."},
    "disclaimer": {"en": "Not an official forecast.", "hi": "यह आधिकारिक पूर्वानुमान नहीं है।", "mr": "हा अधिकृत अंदाज नाही."},
    "no_data": {"en": "No data", "hi": "डेटा नहीं", "mr": "माहिती नाही"},
}

# band names and advice, in the same order as BANDS in app.py
BAND_TEXT = {
    "en": [("Good", "Air is clean. A great time to be outside."),
           ("Satisfactory", "Fine for most people. Very sensitive people may notice slight effects."),
           ("Moderate", "Okay for most people. If you have asthma or heart problems, keep long outdoor exercise short."),
           ("Poor", "Uncomfortable for many people. Cut down on long or hard outdoor activity."),
           ("Very Poor", "Unhealthy. Avoid outdoor exercise and consider a mask outside."),
           ("Severe", "Hazardous. Stay indoors as much as you can.")],
    "hi": [("अच्छा", "हवा साफ़ है। बाहर जाने का अच्छा समय है।"),
           ("संतोषजनक", "ज़्यादातर लोगों के लिए ठीक है। बहुत संवेदनशील लोगों को हल्का असर महसूस हो सकता है।"),
           ("मध्यम", "ज़्यादातर लोगों के लिए ठीक है। अस्थमा या दिल की बीमारी हो तो लंबी बाहरी कसरत कम रखें।"),
           ("खराब", "कई लोगों को तकलीफ़ हो सकती है। लंबी या भारी बाहरी गतिविधि कम करें।"),
           ("बहुत खराब", "हवा अस्वास्थ्यकर है। बाहर कसरत न करें और मास्क पहनने पर विचार करें।"),
           ("गंभीर", "खतरनाक। जितना हो सके घर के अंदर रहें।")],
    "mr": [("चांगली", "हवा स्वच्छ आहे. बाहेर जाण्यासाठी उत्तम वेळ."),
           ("समाधानकारक", "बहुतेक लोकांसाठी ठीक आहे. अतिसंवेदनशील लोकांना थोडा त्रास जाणवू शकतो."),
           ("मध्यम", "बहुतेक लोकांसाठी ठीक आहे. दमा किंवा हृदयविकार असल्यास बाहेरचा दीर्घ व्यायाम कमी करा."),
           ("वाईट", "अनेकांना त्रास होऊ शकतो. बाहेरची दीर्घ किंवा जड कामे कमी करा."),
           ("अतिशय वाईट", "हवा आरोग्यास हानिकारक आहे. बाहेर व्यायाम टाळा आणि मास्क वापरण्याचा विचार करा."),
           ("गंभीर", "धोकादायक. शक्य तितके घरातच रहा.")],
}

STATIONS = {
    "hi": {"Colaba": "कोलाबा", "Kurla": "कुर्ला", "Mahape": "महापे", "Powai": "पवई",
           "Andheri East": "अंधेरी पूर्व", "Borivali East": "बोरीवली पूर्व"},
    "mr": {"Colaba": "कुलाबा", "Kurla": "कुर्ला", "Mahape": "महापे", "Powai": "पवई",
           "Andheri East": "अंधेरी पूर्व", "Borivali East": "बोरिवली पूर्व"},
}

# Monday first (pandas dayofweek: Monday = 0)
DAYS = {"en": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "hi": ["सोम", "मंगल", "बुध", "गुरु", "शुक्र", "शनि", "रवि"],
        "mr": ["सोम", "मंगळ", "बुध", "गुरु", "शुक्र", "शनि", "रवि"]}
MONTHS = {"en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
          "hi": ["जन", "फ़र", "मार्च", "अप्रैल", "मई", "जून", "जुल", "अग", "सित", "अक्टू", "नव", "दिस"],
          "mr": ["जाने", "फेब्रु", "मार्च", "एप्रि", "मे", "जून", "जुलै", "ऑग", "सप्टें", "ऑक्टो", "नोव्हें", "डिसें"]}


def tr(key, lang, **values):
    """Look up a sentence in the chosen language and fill in the {blanks}."""
    return TEXT[key][lang].format(**values)


def station_name(short_name, lang):
    return STATIONS.get(lang, {}).get(short_name, short_name)


def when(ts, lang):
    """'07:30 AM, Sun 20 Dec' in the chosen language."""
    return f"{ts:%I:%M %p}, {DAYS[lang][ts.dayofweek]} {ts.day} {MONTHS[lang][ts.month - 1]}"


def hour_day(ts, lang):
    """'03 AM on Sun' (English) or 'रवि 03 AM' (Hindi / Marathi)."""
    day = DAYS[lang][ts.dayofweek]
    return f"{ts:%I %p} on {day}" if lang == "en" else f"{day} {ts:%I %p}"


def chart_day_expr(lang):
    """Vega expression for the chart's time labels, e.g. 'सोम 12 AM'. Vega counts days from Sunday."""
    names = DAYS[lang][6:] + DAYS[lang][:6]
    return f"{names}[day(datum.value)] + ' ' + timeFormat(datum.value, '%I %p')"

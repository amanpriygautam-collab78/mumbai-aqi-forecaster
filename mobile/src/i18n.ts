// All words shown in the app, in English, Hindi and Marathi (same wording as the website's i18n.py).
export type Lang = 'en' | 'hi' | 'mr';

export const LANG_LABELS: { code: Lang; label: string }[] = [
  { code: 'en', label: 'English' },
  { code: 'hi', label: 'हिंदी' },
  { code: 'mr', label: 'मराठी' },
];

const TEXT = {
  title: { en: 'Mumbai Air', hi: 'मुंबई की हवा', mr: 'मुंबईची हवा' },
  tagline: { en: '72-hour PM2.5 forecast', hi: '72 घंटे का PM2.5 पूर्वानुमान', mr: '72 तासांचा PM2.5 अंदाज' },
  now: { en: 'Right now', hi: 'अभी', mr: 'आत्ता' },
  now_short: { en: 'Now', hi: 'अभी', mr: 'आत्ता' },
  updated: { en: 'Reading at {t}', hi: 'रीडिंग {t}', mr: 'नोंद {t}' },
  in6: { en: 'In 6 hours', hi: '6 घंटे में', mr: '6 तासांत' },
  tomorrow: { en: 'Tomorrow', hi: 'कल', mr: 'उद्या' },
  in3d: { en: 'In 3 days', hi: '3 दिन में', mr: '3 दिवसांत' },
  likely: { en: 'likely {a}–{b}', hi: 'संभावित {a}–{b}', mr: 'शक्यता {a}–{b}' },
  chart: { en: 'Next 72 hours', hi: 'अगले 72 घंटे', mr: 'पुढील 72 तास' },
  chart_sub: {
    en: 'Bar = best guess · thin line = likely range',
    hi: 'बार = सबसे संभावित अनुमान · पतली रेखा = संभावित दायरा',
    mr: 'बार = सर्वात संभाव्य अंदाज · पातळ रेषा = संभाव्य मर्यादा',
  },
  all: { en: 'All stations', hi: 'सभी स्टेशन', mr: 'सर्व स्थानके' },
  stale: {
    en: "This station hasn't reported for {h} hours.",
    hi: 'इस स्टेशन ने {h} घंटों से रिपोर्ट नहीं किया है।',
    mr: 'या स्थानकाकडून {h} तासांपासून नोंद आलेली नाही.',
  },
  error: {
    en: "Can't load the forecast. Check your internet connection, then pull down to retry.",
    hi: 'पूर्वानुमान लोड नहीं हो पा रहा। इंटरनेट कनेक्शन जाँचें, फिर दोबारा कोशिश के लिए नीचे खींचें।',
    mr: 'अंदाज लोड होत नाही. इंटरनेट कनेक्शन तपासा, मग पुन्हा प्रयत्नासाठी खाली ओढा.',
  },
  disclaimer: { en: 'Not an official forecast.', hi: 'यह आधिकारिक पूर्वानुमान नहीं है।', mr: 'हा अधिकृत अंदाज नाही.' },
  no_data: { en: 'No data', hi: 'डेटा नहीं', mr: 'माहिती नाही' },
} as const;

export function tr(key: keyof typeof TEXT, lang: Lang, values: Record<string, string | number> = {}) {
  let s: string = TEXT[key][lang];
  for (const [k, v] of Object.entries(values)) s = s.replace(`{${k}}`, String(v));
  return s;
}

// India's PM2.5 bands: upper limit, colour, and name + advice in each language
export const BANDS: { limit: number; color: string; text: Record<Lang, [string, string]> }[] = [
  { limit: 30, color: '#22C55E', text: {
    en: ['Good', 'Air is clean. A great time to be outside.'],
    hi: ['अच्छा', 'हवा साफ़ है। बाहर जाने का अच्छा समय है।'],
    mr: ['चांगली', 'हवा स्वच्छ आहे. बाहेर जाण्यासाठी उत्तम वेळ.'] } },
  { limit: 60, color: '#A3E635', text: {
    en: ['Satisfactory', 'Fine for most people. Very sensitive people may notice slight effects.'],
    hi: ['संतोषजनक', 'ज़्यादातर लोगों के लिए ठीक है। बहुत संवेदनशील लोगों को हल्का असर महसूस हो सकता है।'],
    mr: ['समाधानकारक', 'बहुतेक लोकांसाठी ठीक आहे. अतिसंवेदनशील लोकांना थोडा त्रास जाणवू शकतो.'] } },
  { limit: 90, color: '#FACC15', text: {
    en: ['Moderate', 'Okay for most people. If you have asthma or heart problems, keep long outdoor exercise short.'],
    hi: ['मध्यम', 'ज़्यादातर लोगों के लिए ठीक है। अस्थमा या दिल की बीमारी हो तो लंबी बाहरी कसरत कम रखें।'],
    mr: ['मध्यम', 'बहुतेक लोकांसाठी ठीक आहे. दमा किंवा हृदयविकार असल्यास बाहेरचा दीर्घ व्यायाम कमी करा.'] } },
  { limit: 120, color: '#FB923C', text: {
    en: ['Poor', 'Uncomfortable for many people. Cut down on long or hard outdoor activity.'],
    hi: ['खराब', 'कई लोगों को तकलीफ़ हो सकती है। लंबी या भारी बाहरी गतिविधि कम करें।'],
    mr: ['वाईट', 'अनेकांना त्रास होऊ शकतो. बाहेरची दीर्घ किंवा जड कामे कमी करा.'] } },
  { limit: 250, color: '#F87171', text: {
    en: ['Very Poor', 'Unhealthy. Avoid outdoor exercise and consider a mask outside.'],
    hi: ['बहुत खराब', 'हवा अस्वास्थ्यकर है। बाहर कसरत न करें और मास्क पहनने पर विचार करें।'],
    mr: ['अतिशय वाईट', 'हवा आरोग्यास हानिकारक आहे. बाहेर व्यायाम टाळा आणि मास्क वापरण्याचा विचार करा.'] } },
  { limit: Infinity, color: '#E11D48', text: {
    en: ['Severe', 'Hazardous. Stay indoors as much as you can.'],
    hi: ['गंभीर', 'खतरनाक। जितना हो सके घर के अंदर रहें।'],
    mr: ['गंभीर', 'धोकादायक. शक्य तितके घरातच रहा.'] } },
];

const LIGHT_COLORS = ['#15803D', '#4D7C0F', '#B45309', '#C2410C', '#B91C1C', '#7F1D1D'];

export function band(value: number | null | undefined, lang: Lang, dark = true) {
  if (value == null) return { name: tr('no_data', lang), color: '#94A3B8', advice: '' };
  const i = BANDS.findIndex((x) => value <= x.limit);
  const b = BANDS[i];
  return { name: b.text[lang][0], color: dark ? b.color : LIGHT_COLORS[i], advice: b.text[lang][1] };
}

const STATION_NAMES: Record<string, Record<Lang, string>> = {
  Colaba: { en: 'Colaba', hi: 'कोलाबा', mr: 'कुलाबा' },
  Kurla: { en: 'Kurla', hi: 'कुर्ला', mr: 'कुर्ला' },
  Mahape: { en: 'Mahape', hi: 'महापे', mr: 'महापे' },
  Powai: { en: 'Powai', hi: 'पवई', mr: 'पवई' },
  'Andheri East': { en: 'Andheri East', hi: 'अंधेरी पूर्व', mr: 'अंधेरी पूर्व' },
  'Borivali East': { en: 'Borivali East', hi: 'बोरीवली पूर्व', mr: 'बोरिवली पूर्व' },
};

// "Kurla, Mumbai - MPCB" -> "Kurla" (or कुर्ला)
export function stationName(full: string, lang: Lang) {
  const short = full.split(',')[0].replace('Chakala-Andheri East', 'Andheri East');
  return STATION_NAMES[short]?.[lang] ?? short;
}

const DAYS: Record<Lang, string[]> = {   // Sunday first, like JavaScript's getDay()
  en: ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'],
  hi: ['रवि', 'सोम', 'मंगल', 'बुध', 'गुरु', 'शुक्र', 'शनि'],
  mr: ['रवि', 'सोम', 'मंगळ', 'बुध', 'गुरु', 'शुक्र', 'शनि'],
};

// Times are shown in Mumbai time (IST = UTC + 5:30) whatever the phone's time zone is
function ist(iso: string) {
  const d = new Date(new Date(iso).getTime() + 5.5 * 3600 * 1000);
  return { day: d.getUTCDay(), h: d.getUTCHours(), m: d.getUTCMinutes() };
}

export function dayHour(iso: string, lang: Lang) {
  const t = ist(iso);
  const h12 = t.h % 12 === 0 ? 12 : t.h % 12;
  return `${DAYS[lang][t.day]} ${h12}${t.h < 12 ? 'am' : 'pm'}`;
}

export function clock(iso: string, lang: Lang) {
  const t = ist(iso);
  const h12 = t.h % 12 === 0 ? 12 : t.h % 12;
  return `${DAYS[lang][t.day]} ${h12}:${String(t.m).padStart(2, '0')} ${t.h < 12 ? 'AM' : 'PM'}`;
}

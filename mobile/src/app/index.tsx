// The app's home screen: current PM2.5, the next 72 hours, and all stations.
// It reads everything from our FastAPI server (the same API the website uses).
import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  ActivityIndicator, Pressable, RefreshControl, ScrollView, StyleSheet, Text, useColorScheme, View,
} from 'react-native';
import { StatusBar } from 'expo-status-bar';
import { SafeAreaView } from 'react-native-safe-area-context';

import { API_URL } from '@/config';
import { band, clock, dayHour, LANG_LABELS, Lang, stationName, tr } from '@/i18n';
import { GodecLogo } from '@/GodecLogo';

type Point = { horizon_h: number; time: string; pm25: number; low: number; high: number };
type Forecast = { station: string; as_of: string; pm25_now: number | null; data_age_hours: number; forecast: Point[] };

// The two colour themes. Every colour on the screen comes from one of these.
const THEMES = {
  dark: { bg: '#0B1020', card: '#151B2E', border: '#26304A', text: '#F1F5F9', muted: '#94A3B8',
    soft: '#CBD5E1', accent: '#FBBF24', accentBg: 'rgba(251,191,36,0.14)', warn: '#FDE68A', error: '#FCA5A5',
    range: 'rgba(255,255,255,0.35)', dotBg: '#0B1020', dotBorder: '#FFFFFF' },
  light: { bg: '#F4F6F8', card: '#FFFFFF', border: '#E2E8F0', text: '#0F172A', muted: '#64748B',
    soft: '#334155', accent: '#B45309', accentBg: 'rgba(180,83,9,0.10)', warn: '#92400E', error: '#B91C1C',
    range: 'rgba(15,23,42,0.30)', dotBg: '#FFFFFF', dotBorder: '#0F172A' },
};
type Theme = typeof THEMES.dark;

export default function Home() {
  const phoneScheme = useColorScheme();                    // the phone's own light/dark setting
  const [mode, setMode] = useState<'light' | 'dark' | null>(null);   // null = follow the phone
  const isDark = (mode ?? phoneScheme ?? 'dark') === 'dark';
  const t = isDark ? THEMES.dark : THEMES.light;
  const s = useMemo(() => makeStyles(t), [t]);

  const [lang, setLang] = useState<Lang>('en');
  const [data, setData] = useState<Record<string, Forecast | null>>({});
  const [stations, setStations] = useState<string[]>([]);
  const [selected, setSelected] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  // Download the latest forecasts for all stations
  const load = useCallback(async () => {
    setError(false);
    setLoading(true);
    try {
      // one file with everything, published every hour by the GitHub job
      const r = await fetch(`${API_URL}/all.json`, { cache: 'no-store' });
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const all: { stations: string[]; forecasts: Record<string, Forecast | null> } = await r.json();
      const list = all.stations;
      setStations(list);
      setData(all.forecasts);
      setSelected((cur) => cur ?? list.find((st) => st.startsWith('Kurla')) ?? list[0]);
    } catch {
      setError(true);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const fc = selected ? data[selected] : null;
  const now = fc?.pm25_now ?? null;
  const b = band(now, lang, isDark);
  const at = (h: number) => fc?.forecast.find((p) => p.horizon_h === h);

  return (
    <SafeAreaView style={s.screen}>
      <StatusBar style={isDark ? 'light' : 'dark'} />
      <ScrollView
        contentContainerStyle={s.page}
        refreshControl={<RefreshControl refreshing={loading} onRefresh={load} tintColor={t.accent} />}>
        {/* ---- Godec logo (top left) ---- */}
        <View style={{ marginBottom: 14 }}>
          <GodecLogo height={26} color={isDark ? '#FFFFFF' : '#1E2A38'} />
        </View>

        {/* ---- title + light/dark button ---- */}
        <View style={s.rowBetween}>
          <View style={{ flexShrink: 1 }}>
            <Text style={s.title}>{tr('title', lang)}</Text>
            <Text style={s.muted}>{tr('tagline', lang)}</Text>
          </View>
          <Pressable onPress={() => setMode(isDark ? 'light' : 'dark')} style={s.modeBtn}>
            <Text style={{ fontSize: 20 }}>{isDark ? '☀️' : '🌙'}</Text>
          </Pressable>
        </View>

        {/* ---- language buttons ---- */}
        <View style={[s.row, { marginTop: 12 }]}>
          {LANG_LABELS.map((l) => (
            <Pill key={l.code} s={s} t={t} label={l.label} active={lang === l.code} onPress={() => setLang(l.code)} />
          ))}
        </View>

        {error && <Text style={[s.card, s.error]}>{tr('error', lang)}</Text>}
        {loading && !fc && <ActivityIndicator color={t.accent} style={{ marginTop: 40 }} />}

        {fc && (
          <>
            {/* ---- station buttons (swipe sideways) ---- */}
            <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginTop: 14 }}>
              {stations.map((st) => (
                <Pill key={st} s={s} t={t} label={stationName(st, lang)} active={st === selected}
                  onPress={() => setSelected(st)} />
              ))}
            </ScrollView>

            {/* ---- right now ---- */}
            <View style={s.card}>
              <View style={s.rowBetween}>
                <Text style={s.label}>
                  {tr('now', lang)} · {tr('updated', lang, { t: clock(fc.as_of, lang) })}
                </Text>
                <Text style={[s.band, { color: b.color, borderColor: b.color }]}>{b.name}</Text>
              </View>
              <Text style={s.big}>
                {now == null ? '—' : Math.round(now)} <Text style={s.unit}>µg/m³</Text>
              </Text>
              <Scale value={now} s={s} />
              <Text style={s.advice}>{b.advice}</Text>
              {fc.data_age_hours > 6 && (
                <Text style={s.warn}>{tr('stale', lang, { h: Math.round(fc.data_age_hours) })}</Text>
              )}
            </View>

            {/* ---- 6h / tomorrow / 3 days ---- */}
            <View style={[s.row, { gap: 10 }]}>
              {([[6, 'in6'], [24, 'tomorrow'], [72, 'in3d']] as const).map(([h, key]) => {
                const p = at(h);
                const pb = band(p?.pm25, lang, isDark);
                return (
                  <View key={h} style={[s.card, s.mini]}>
                    <Text style={s.label}>{tr(key, lang)}</Text>
                    <Text style={s.mid}>{p ? Math.round(p.pm25) : '—'}</Text>
                    <Text style={[s.small, { color: pb.color, fontWeight: '700' }]}>{pb.name}</Text>
                    {p && <Text style={s.small}>{tr('likely', lang, { a: Math.round(p.low), b: Math.round(p.high) })}</Text>}
                  </View>
                );
              })}
            </View>

            {/* ---- 72-hour chart ---- */}
            <View style={s.card}>
              <Text style={s.h2}>{tr('chart', lang)}</Text>
              <Text style={[s.small, { marginBottom: 12 }]}>{tr('chart_sub', lang)}</Text>
              <BarChart fc={fc} lang={lang} isDark={isDark} s={s} t={t} />
            </View>

            {/* ---- all stations ---- */}
            <Text style={[s.h2, { marginTop: 18 }]}>{tr('all', lang)}</Text>
            {[...stations]
              .sort((a, z) => (data[z]?.pm25_now ?? -1) - (data[a]?.pm25_now ?? -1))
              .map((st) => {
                const d = data[st];
                const v = d?.pm25_now ?? null;
                const tom = d?.forecast.find((p) => p.horizon_h === 24)?.pm25;
                const vb = band(v, lang, isDark);
                const tb = band(tom, lang, isDark);
                return (
                  <Pressable key={st} onPress={() => setSelected(st)}
                    style={[s.card, s.rowBetween, st === selected && { borderColor: t.accent, borderWidth: 2 }]}>
                    <View style={s.row}>
                      <Text style={[s.badge, { color: vb.color, backgroundColor: vb.color + '22' }]}>
                        {v == null ? '—' : Math.round(v)}
                      </Text>
                      <View>
                        <Text style={s.name}>{stationName(st, lang)}</Text>
                        <Text style={[s.small, { color: vb.color }]}>{vb.name}</Text>
                      </View>
                    </View>
                    <View style={{ alignItems: 'flex-end' }}>
                      <Text style={s.small}>{tr('tomorrow', lang)}</Text>
                      <Text style={[s.name, { color: tb.color }]}>{tom == null ? '—' : Math.round(tom)}</Text>
                    </View>
                  </Pressable>
                );
              })}
            <Text style={[s.small, { textAlign: 'center', marginTop: 14 }]}>{tr('disclaimer', lang)}</Text>
          </>
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

type S = ReturnType<typeof makeStyles>;

function Pill({ label, active, onPress, s, t }: { label: string; active: boolean; onPress: () => void; s: S; t: Theme }) {
  return (
    <Pressable onPress={onPress} style={[s.pill, active && s.pillActive]}>
      <Text style={[s.pillText, active && { color: t.accent }]}>{label}</Text>
    </Pressable>
  );
}

// Coloured bar from 0 to 250+ with a dot at the current value
function Scale({ value, s }: { value: number | null; s: S }) {
  const colors = ['#22C55E', '#A3E635', '#FACC15', '#FB923C', '#F87171', '#E11D48'];
  const widths = [12, 12, 12, 12, 26, 26];   // % of the bar: 0-30, 30-60, 60-90, 90-120, 120-250, 250+
  const v = value ?? 0;
  const raw = v <= 120 ? v * 0.4 : v <= 250 ? 48 + ((v - 120) / 130) * 26 : 74 + Math.min((v - 250) / 250, 1) * 26;
  const pos = Math.min(Math.max(raw, 2), 98);
  return (
    <View style={{ marginVertical: 14 }}>
      <View style={s.scale}>
        {colors.map((c, i) => <View key={c} style={{ width: `${widths[i]}%`, backgroundColor: c }} />)}
      </View>
      <View style={[s.dot, { left: `${pos}%` }]} />
    </View>
  );
}

// Simple bar chart made of plain Views: one bar per forecast point, a thin line for the likely range
function BarChart({ fc, lang, isDark, s, t }: { fc: Forecast; lang: Lang; isDark: boolean; s: S; t: Theme }) {
  const pts = [
    { label: tr('now_short', lang), time: fc.as_of, pm25: fc.pm25_now ?? 0, low: fc.pm25_now ?? 0, high: fc.pm25_now ?? 0 },
    ...fc.forecast.map((p) => ({ label: p.horizon_h < 24 ? `${p.horizon_h}h` : `${p.horizon_h / 24}d`, ...p })),
  ];
  const max = Math.max(...pts.map((p) => p.high), 60);
  const H = 160;
  return (
    // every column has the same fixed parts, lined up from the top, so the bars always sit on one baseline
    <View style={{ flexDirection: 'row', alignItems: 'flex-start', justifyContent: 'space-between' }}>
      {pts.map((p, i) => (
        <View key={i} style={{ alignItems: 'center', flex: 1 }}>
          <Text style={[s.small, { color: t.text, fontWeight: '700' }]}>{Math.round(p.pm25)}</Text>
          <View style={{ height: H, width: 22, justifyContent: 'flex-end' }}>
            {/* likely range */}
            <View style={{ position: 'absolute', left: 10, width: 2, backgroundColor: t.range,
              bottom: (p.low / max) * H, height: Math.max(((p.high - p.low) / max) * H, 1) }} />
            {/* best guess */}
            <View style={{ height: (p.pm25 / max) * H, backgroundColor: band(p.pm25, lang, isDark).color,
              borderRadius: 6, opacity: 0.85 }} />
          </View>
          <Text style={[s.small, { marginTop: 6 }]} numberOfLines={1}>{p.label}</Text>
          <Text style={[s.small, { fontSize: 9, height: 24, textAlign: 'center' }]} numberOfLines={2}>
            {i === 0 ? '' : dayHour(p.time, lang)}
          </Text>
        </View>
      ))}
    </View>
  );
}

function makeStyles(t: Theme) {
  return StyleSheet.create({
    screen: { flex: 1, backgroundColor: t.bg },
    page: { padding: 16, paddingBottom: 40 },
    row: { flexDirection: 'row', alignItems: 'center', gap: 8 },
    rowBetween: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' },
    title: { color: t.text, fontSize: 30, fontWeight: '800' },
    muted: { color: t.muted, fontSize: 14 },
    modeBtn: { width: 44, height: 44, borderRadius: 22, alignItems: 'center', justifyContent: 'center',
      backgroundColor: t.card, borderWidth: 1, borderColor: t.border },
    card: { backgroundColor: t.card, borderRadius: 18, padding: 16, marginTop: 12, borderWidth: 1, borderColor: t.border },
    mini: { flex: 1, padding: 12 },
    label: { color: t.muted, fontSize: 12, flexShrink: 1 },
    big: { color: t.text, fontSize: 64, fontWeight: '800', marginTop: 4 },
    unit: { color: t.muted, fontSize: 16, fontWeight: '400' },
    mid: { color: t.text, fontSize: 26, fontWeight: '800', marginVertical: 2 },
    small: { color: t.muted, fontSize: 12 },
    advice: { color: t.soft, fontSize: 14, lineHeight: 20 },
    warn: { color: t.warn, fontSize: 13, marginTop: 10 },
    error: { color: t.error, fontSize: 14, lineHeight: 20 },
    band: { fontWeight: '700', fontSize: 13, borderWidth: 1, borderRadius: 999, paddingHorizontal: 10, paddingVertical: 4 },
    h2: { color: t.text, fontSize: 18, fontWeight: '700' },
    name: { color: t.text, fontSize: 16, fontWeight: '700' },
    badge: { width: 46, height: 46, borderRadius: 12, textAlign: 'center', textAlignVertical: 'center',
      lineHeight: 46, fontSize: 18, fontWeight: '800', overflow: 'hidden', marginRight: 6 },
    pill: { paddingHorizontal: 14, paddingVertical: 8, borderRadius: 999, marginRight: 8,
      backgroundColor: t.card, borderWidth: 1, borderColor: t.border },
    pillActive: { borderColor: t.accent, backgroundColor: t.accentBg },
    pillText: { color: t.text, fontSize: 14, fontWeight: '600' },
    scale: { height: 8, borderRadius: 999, overflow: 'hidden', flexDirection: 'row' },
    dot: { position: 'absolute', top: -6, width: 20, height: 20, marginLeft: -10, borderRadius: 10,
      backgroundColor: t.dotBg, borderWidth: 3, borderColor: t.dotBorder },
  });
}

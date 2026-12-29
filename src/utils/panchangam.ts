/*
 * Shriradhakrishnasharnam Informatics — Shriradhakrishna Software Ecosystem
 * Copyright (C) 2026 Shriradhakrishnasharnam Informatics
 * Founder: B. R. Shriradhakrishnasharnam
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

export interface CityPreset {
  id: string;
  name_en: string;
  name_hi: string;
  name_sa: string;
  lat: number;
  lon: number;
}

export const PANCHANG_CITIES: CityPreset[] = [
  { id: 'varanasi', name_en: 'Varanasi', name_hi: 'वाराणसी', name_sa: 'काशी (वाराणसी)', lat: 25.3176, lon: 82.9739 },
  { id: 'mathura', name_en: 'Mathura', name_hi: 'मथुरा', name_sa: 'मथुरा', lat: 27.4924, lon: 77.6737 },
  { id: 'delhi', name_en: 'New Delhi', name_hi: 'नई दिल्ली', name_sa: 'नवदेहली', lat: 28.6139, lon: 77.2090 },
  { id: 'patna', name_en: 'Patna', name_hi: 'पटना', name_sa: 'पाटलिपुत्रम्', lat: 25.5941, lon: 85.1376 },
  { id: 'ujjain', name_en: 'Ujjain', name_hi: 'उज्जैन', name_sa: 'अवन्तिका (उज्जयिनी)', lat: 23.1765, lon: 75.7885 },
  { id: 'tirupati', name_en: 'Tirupati', name_hi: 'तिरुपति', name_sa: 'तिरुपतिः', lat: 13.6288, lon: 79.4192 },
  { id: 'bengaluru', name_en: 'Bengaluru', name_hi: 'बेंगलुरु', name_sa: 'बेङ्गलूरु', lat: 12.9716, lon: 77.5946 },
  { id: 'mumbai', name_en: 'Mumbai', name_hi: 'मुंबई', name_sa: 'मुम्बई', lat: 19.0760, lon: 72.8777 },
];

export const TITHIS = [
  'प्रतिपदा', 'द्वितीया', 'तृतीया', 'चतुर्थी', 'पञ्चमी',
  'षष्ठी', 'सप्तमी', 'अष्टमी', 'नवमी', 'दशमी',
  'एकादशी', 'द्वादशी', 'त्रयोदशी', 'चतुर्दशी', 'पूर्णिमा / अमावास्या',
];

export const NAKSHATRAS = [
  'अश्विनी', 'भरणी', 'कृत्तिका', 'रोहिणी', 'मृगशिरा', 'आर्द्रा', 'पुनर्वसु', 'पुष्य', 'आश्लेषा',
  'मघा', 'पूर्वफाल्गुनी', 'उत्तरफाल्गुनी', 'हस्त', 'चित्रा', 'स्वाति', 'विशाखा', 'अनुराधा', 'ज्येष्ठा',
  'मूल', 'पूर्वाषाढा', 'उत्तराषाढा', 'श्रवण', 'धनिष्ठा', 'शतभिषा', 'पूर्वभाद्रपदा', 'उत्तरभाद्रपदा', 'रेवती',
];

export const YOGAS = [
  'विष्कम्भ', 'प्रीति', 'आयुष्मान्', 'सौभाग्य', 'शोभन', 'अतिगण्ड', 'सुकर्मा', 'धृति', 'शूल',
  'गण्ड', 'वृद्धि', 'ध्रुव', 'व्याघात', 'हर्षण', 'वज्र', 'सिद्धि', 'व्यतीपात', 'वरीयान्',
  'परिघ', 'शिव', 'सिद्ध', 'साध्य', 'शुभ', 'शुक्ल', 'ब्रह्म', 'ऐन्द्र', 'वैधृति',
];

export const KARANAS = ['बव', 'बालव', 'कौलव', 'तैतिल', 'गर', 'वणिज', 'विष्टि (भद्रा)', 'शकुनि', 'चतुष्पाद', 'नाग', 'किंस्तुघ्न'];

export const VARAS_SA = ['रविवासरः', 'सोमवासरः', 'मङ्गलवासरः', 'बुधवासरः', 'गुरुवासरः', 'शुक्रवासरः', 'शनिवासरः'];
export const VARAS_HI = ['रविवार', 'सोमवार', 'मंगलवार', 'बुधवार', 'गुरुवार', 'शुक्रवार', 'शनिवार'];
export const VARAS_EN = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];

export const MASAS = [
  'चैत्रः', 'वैशाखः', 'ज्येष्ठः', 'आषाढः', 'श्रावणः', 'भाद्रपदः',
  'आश्विनः', 'कार्तिकः', 'मार्गशीर्षः', 'पौषः', 'माघः', 'फाल्गुनः',
];

export const SAMVATSARAS = [
  'प्रभव', 'विभव', 'शुक्ल', 'प्रमोदूत', 'प्रजापति', 'अङ्गिरा', 'श्रीमुख', 'भाव', 'युवा', 'धाता',
  'ईश्वर', 'बहुधान्य', 'प्रमाथी', 'विक्रम', 'वृष', 'चित्रभानु', 'सुभानु', 'तारण', 'पार्थिव', 'व्यय',
  'सर्वजित्', 'सर्वधारी', 'विरोधी', 'विकृति', 'खर', 'नन्दन', 'विजय', 'जय', 'मन्मथ', 'दुर्मुख',
  'हेमलम्ब', 'विलम्ब', 'विकारी', 'शार्वरी', 'प्लव', 'शुभकृत्', 'शोभकृत्', 'क्रोधी', 'विश्वावसु', 'पराभव',
  'प्लवङ्ग', 'कीलक', 'सौम्य', 'साधारण', 'विरोधकृत्', 'परिधावी', 'प्रमादी', 'आनन्द', 'राक्षस', 'नल',
  'पिङ्गल', 'कालयुक्त', 'सिद्धार्थी', 'रौद्र', 'दुर्मति', 'दुन्दुभि', 'रुधिरोद्गारी', 'रक्ताक्ष', 'क्रोधन', 'अक्षय',
];

function normDeg(x: number): number {
  return ((x % 360) + 360) % 360;
}

function julianDay(date: Date): number {
  return date.getTime() / 86400000 + 2440587.5;
}

function fmtHM(hoursLocal: number): string {
  const h = Math.floor(((hoursLocal % 24) + 24) % 24);
  const m = Math.round((((hoursLocal % 24) + 24) % 24 - h) * 60);
  const adjH = m === 60 ? (h + 1) % 24 : h;
  const adjM = m === 60 ? 0 : m;
  return `${String(adjH).padStart(2, '0')}:${String(adjM).padStart(2, '0')}`;
}

export interface PanchangamSnapshot {
  dateLabel: string;
  city: CityPreset;
  samvatsara: string;
  masa: string;
  paksha: string;
  tithi: string;
  vara_sa: string;
  vara_hi: string;
  vara_en: string;
  nakshatra: string;
  yoga: string;
  karana: string;
  sunrise: string;
  sunset: string;
  vikramSamvat: number;
}

/**
 * Lightweight offline astronomical Pañcāṅgam estimate (Lahiri ayanāṃśa approximation)
 * for quick daily awareness on the Home Sanctuary & Reference tab.
 */
export function computePanchangam(date = new Date(), cityId = 'varanasi'): PanchangamSnapshot {
  const city = PANCHANG_CITIES.find((c) => c.id === cityId) ?? PANCHANG_CITIES[0];
  const jd = julianDay(date);
  const d = jd - 2451545.0; // days since J2000

  // Mean solar & lunar longitudes (degrees)
  const sunM = normDeg(357.5291 + 0.98560028 * d);
  const sunL = normDeg(280.4665 + 0.98564736 * d + 1.9148 * Math.sin((sunM * Math.PI) / 180));
  const moonM = normDeg(134.963 + 13.064993 * d);
  const moonL = normDeg(218.316 + 13.176396 * d + 6.289 * Math.sin((moonM * Math.PI) / 180));

  // Lahiri ayanamsa approximation
  const ayan = 23.856 + 0.00003819 * d;
  const sunSid = normDeg(sunL - ayan);
  const moonSid = normDeg(moonL - ayan);

  const elong = normDeg(moonSid - sunSid);
  const tithiIdx = Math.floor(elong / 12); // 0..29
  const paksha = tithiIdx < 15 ? 'शुक्लपक्षः' : 'कृष्णपक्षः';
  const tithi = tithiIdx === 14 ? 'पूर्णिमा' : tithiIdx === 29 ? 'अमावास्या' : TITHIS[tithiIdx % 15];

  const nakIdx = Math.floor(moonSid / (360 / 27));
  const yogaIdx = Math.floor(normDeg(sunSid + moonSid) / (360 / 27));
  const karanaHalf = Math.floor(elong / 6);
  const karana = karanaHalf === 0 ? 'किंस्तुघ्न' : karanaHalf >= 57 ? KARANAS[7 + (karanaHalf - 57)] : KARANAS[(karanaHalf - 1) % 7];

  const masaIdx = Math.floor(sunSid / 30) % 12;
  const yr = date.getFullYear();
  const mo = date.getMonth() + 1;
  const vikramSamvat = mo >= 4 ? yr + 57 : yr + 56;
  const samvatIdx = ((vikramSamvat - 1987) % 60 + 60) % 60;

  // Approximate sunrise/sunset in IST (+5:30)
  const dayOfYear = Math.floor((Date.UTC(yr, date.getMonth(), date.getDate()) - Date.UTC(yr, 0, 0)) / 86400000);
  const decl = 23.44 * Math.sin(((2 * Math.PI) / 365) * (dayOfYear - 81));
  const latRad = (city.lat * Math.PI) / 180;
  const decRad = (decl * Math.PI) / 180;
  const cosH = Math.max(-1, Math.min(1, -Math.tan(latRad) * Math.tan(decRad)));
  const halfDayHrs = (Math.acos(cosH) * 180) / Math.PI / 15;
  const noonIST = 12 + (82.5 - city.lon) / 15;
  const sunrise = fmtHM(noonIST - halfDayHrs);
  const sunset = fmtHM(noonIST + halfDayHrs);

  const dow = date.getDay();
  return {
    dateLabel: date.toISOString().slice(0, 10),
    city,
    samvatsara: SAMVATSARAS[samvatIdx],
    masa: MASAS[masaIdx],
    paksha,
    tithi,
    vara_sa: VARAS_SA[dow],
    vara_hi: VARAS_HI[dow],
    vara_en: VARAS_EN[dow],
    nakshatra: NAKSHATRAS[nakIdx % 27],
    yoga: YOGAS[yogaIdx % 27],
    karana,
    sunrise,
    sunset,
    vikramSamvat,
  };
}

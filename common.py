# ============================================
# SHARED DATA, STYLING AND HELPERS
# Used by both app.py (main recommendation flow) and the
# pages/ (Cultivation Trends study) so the two stay consistent
# instead of drifting out of sync with duplicated copies.
# ============================================

import json
import numpy as np
import pandas as pd
import streamlit as st

# ============================================
# CUSTOM CSS - DARK NEO-TECHNO THEME (shared across pages;
# Streamlit re-runs a fresh script per page, so this has to be
# injected on every page, but the CSS text itself lives here once)
# ============================================
CSS = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@600;700&family=Poppins:wght@500;600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .main-header {
        background:
            repeating-linear-gradient(0deg, rgba(76,255,196,0.05) 0px, rgba(76,255,196,0.05) 1px, transparent 1px, transparent 24px),
            repeating-linear-gradient(90deg, rgba(76,255,196,0.05) 0px, rgba(76,255,196,0.05) 1px, transparent 1px, transparent 24px),
            linear-gradient(135deg, #05201C 0%, #073B33 55%, #0B5548 100%);
        color: #E8FFF6;
        padding: 28px 24px 24px;
        border-radius: 16px;
        text-align: center;
        margin-bottom: 24px;
        border: 1px solid rgba(76,255,196,0.35);
        box-shadow: 0 0 26px rgba(76,255,196,0.18), 0 8px 24px rgba(0,0,0,0.4);
    }
    .main-header h1 {
        font-family: 'Orbitron', sans-serif;
        font-weight: 700;
        letter-spacing: 1px;
        margin-bottom: 4px;
        color: #4CFFC4;
        text-shadow: 0 0 12px rgba(76,255,196,0.55);
    }
    .main-header p {
        margin: 2px 0;
        color: #B8FCE8;
        opacity: 0.95;
    }
    .badge-row {
        display: flex;
        justify-content: center;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 12px;
    }
    .badge-pill {
        background: rgba(76,255,196,0.08);
        border: 1px solid rgba(76,255,196,0.4);
        border-radius: 999px;
        padding: 4px 14px;
        font-size: 12.5px;
        font-weight: 500;
        color: #9DFFE0;
        box-shadow: 0 0 8px rgba(76,255,196,0.15);
    }

    .crop-card {
        background: linear-gradient(135deg, #0B1F1A, #0F2B22);
        border: none;
        border-left: 4px solid #4CFFC4;
        border-radius: 12px;
        padding: 18px 20px;
        text-align: center;
        box-shadow: 0 0 16px rgba(76,255,196,0.12);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    .crop-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 0 24px rgba(76,255,196,0.25);
    }
    .crop-card .crop-name {
        font-family: 'Orbitron', sans-serif;
        font-size: 21px;
        font-weight: 600;
        color: #4CFFC4;
        margin: 4px 0;
        text-shadow: 0 0 8px rgba(76,255,196,0.4);
    }
    .crop-card .crop-tamil {
        font-size: 13px;
        color: #7FD9C4;
        font-weight: 500;
    }

    .risk-badge {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        border-radius: 999px;
        padding: 8px 18px;
        font-weight: 600;
        font-size: 14px;
    }
    .risk-low {
        background: rgba(76,255,150,0.10);
        border: 1.5px solid #4CFF96;
        color: #8CFFC0;
        box-shadow: 0 0 10px rgba(76,255,150,0.25);
    }
    .risk-medium {
        background: rgba(255,196,0,0.10);
        border: 1.5px solid #FFC400;
        color: #FFDD7A;
        box-shadow: 0 0 10px rgba(255,196,0,0.2);
    }
    .risk-high {
        background: rgba(255,70,90,0.10);
        border: 1.5px solid #FF465A;
        color: #FF9BA6;
        box-shadow: 0 0 10px rgba(255,70,90,0.25);
    }

    div[data-testid="stMetric"] {
        background: #0F161B;
        border-radius: 12px;
        padding: 14px 16px;
        border: 1px solid rgba(76,255,196,0.18);
        box-shadow: 0 0 12px rgba(0,0,0,0.3);
        transition: box-shadow 0.15s ease, transform 0.15s ease;
    }
    div[data-testid="stMetric"]:hover {
        box-shadow: 0 0 18px rgba(76,255,196,0.2);
        transform: translateY(-1px);
    }
    div[data-testid="stMetricLabel"] {
        font-weight: 500;
        color: #8FB6AC;
    }
    div[data-testid="stMetricValue"] {
        color: #4CFFC4 !important;
        text-shadow: 0 0 6px rgba(76,255,196,0.3);
    }
    div[data-testid="stMetricDelta"] {
        color: #7FD9C4 !important;
    }

    div.stButton > button, div.stDownloadButton > button {
        border-radius: 10px;
        font-weight: 600;
        transition: transform 0.12s ease, box-shadow 0.12s ease;
        border: 1px solid rgba(76,255,196,0.4);
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 0 14px rgba(76,255,196,0.3);
    }
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #17E3A8, #4CFFC4);
        border: none;
        color: #04140F;
        font-weight: 700;
        box-shadow: 0 0 22px rgba(76,255,196,0.55), 0 4px 14px rgba(0,0,0,0.35);
    }
    div.stButton > button[kind="primary"]:hover {
        box-shadow: 0 0 30px rgba(76,255,196,0.75), 0 4px 14px rgba(0,0,0,0.35);
        filter: brightness(1.06);
    }
    div.stButton > button[kind="primary"] p {
        color: #04140F;
        font-weight: 700;
    }

    .model-card {
        background: #0F161B;
        border: 1px solid rgba(76,255,196,0.18);
        border-radius: 12px;
        padding: 16px 18px;
        height: 100%;
        box-shadow: 0 0 12px rgba(0,0,0,0.3);
        transition: box-shadow 0.15s ease, transform 0.15s ease;
    }
    .model-card:hover {
        box-shadow: 0 0 18px rgba(76,255,196,0.2);
        transform: translateY(-2px);
    }
    .model-card .model-title {
        font-family: 'Orbitron', sans-serif;
        font-size: 13.5px;
        color: #4CFFC4;
        font-weight: 600;
        margin-bottom: 8px;
        text-shadow: 0 0 6px rgba(76,255,196,0.3);
    }
    .model-card .model-metric {
        font-size: 22px;
        font-weight: 700;
        color: #E8FFF6;
        margin-bottom: 8px;
    }
    .model-card .model-desc {
        font-size: 12.5px;
        color: #8FB6AC;
        line-height: 1.45;
    }

    h3, h4 {
        font-family: 'Orbitron', sans-serif;
        color: #4CFFC4;
        text-shadow: 0 0 6px rgba(76,255,196,0.25);
    }
</style>
"""

# Shared dark-theme styling for Plotly hover tooltips - without this,
# hover boxes render with Plotly's default white background/black text
# which is unreadable against the dark neo-techno theme, and long
# season/factor names get truncated (namelength=-1 disables that).
HOVERLABEL_STYLE = dict(
    bgcolor='#0F161B',
    bordercolor='#4CFFC4',
    font=dict(color='#E8FFF6', family='Inter, sans-serif', size=12.5),
    namelength=-1,
)

# ============================================
# DISTRICT DATA
# ============================================
district_coords = {
    "THANJAVUR":      [10.787, 79.138],
    "VILLUPURAM":     [11.939, 79.493],
    "COIMBATORE":     [11.017, 76.955],
    "THE NILGIRIS":   [11.408, 76.695],
    "DHARMAPURI":     [12.128, 78.158],
    "SALEM":          [11.658, 78.146],
    "MADURAI":        [9.925,  78.119],
    "TIRUCHIRAPALLI": [10.805, 78.687],
    "TIRUNELVELI":    [8.727,  77.695],
    "VELLORE":        [12.916, 79.132],
    "KANCHIPURAM":    [12.833, 79.700],
    "KRISHNAGIRI":    [12.519, 78.214],
    "NAMAKKAL":       [11.220, 78.167],
    "ERODE":          [11.341, 77.728],
    "TIRUPPUR":       [11.108, 77.341],
    "DINDIGUL":       [10.366, 77.973],
    "KARUR":          [10.957, 78.077],
    "PERAMBALUR":     [11.233, 78.880],
    "ARIYALUR":       [11.140, 79.078],
    "NAGAPATTINAM":   [10.765, 79.842],
    "THIRUVARUR":     [10.772, 79.637],
    "PUDUKKOTTAI":    [10.380, 78.820],
    "SIVAGANGA":      [9.847,  78.480],
    "RAMANATHAPURAM": [9.371,  78.830],
    "VIRUDHUNAGAR":   [9.587,  77.952],
    "THENI":          [10.007, 77.476],
    "KANNIYAKUMARI":  [8.088,  77.552],
    "THOOTHUKUDI":    [8.791,  78.128],
    "TIRUVANNAMALAI": [12.225, 79.074],
    "CUDDALORE":      [11.748, 79.768],
    "THIRUVALLUR":    [13.144, 79.909],
}

district_tamil = {
    "THANJAVUR":       "தஞ்சாவூர்",
    "VILLUPURAM":      "விழுப்புரம்",
    "COIMBATORE":      "கோயம்புத்தூர்",
    "THE NILGIRIS":    "நீலகிரி",
    "DHARMAPURI":      "தர்மபுரி",
    "SALEM":           "சேலம்",
    "MADURAI":         "மதுரை",
    "TIRUCHIRAPALLI":  "திருச்சிராப்பள்ளி",
    "TIRUNELVELI":     "திருநெல்வேலி",
    "VELLORE":         "வேலூர்",
    "KANCHIPURAM":     "காஞ்சிபுரம்",
    "KRISHNAGIRI":     "கிருஷ்ணகிரி",
    "NAMAKKAL":        "நாமக்கல்",
    "ERODE":           "ஈரோடு",
    "TIRUPPUR":        "திருப்பூர்",
    "DINDIGUL":        "திண்டுக்கல்",
    "KARUR":           "கரூர்",
    "PERAMBALUR":      "பெரம்பலூர்",
    "ARIYALUR":        "அரியலூர்",
    "NAGAPATTINAM":    "நாகப்பட்டினம்",
    "THIRUVARUR":      "திருவாரூர்",
    "PUDUKKOTTAI":     "புதுக்கோட்டை",
    "SIVAGANGA":       "சிவகங்கை",
    "RAMANATHAPURAM":  "இராமநாதபுரம்",
    "VIRUDHUNAGAR":    "விருதுநகர்",
    "THENI":           "தேனி",
    "KANNIYAKUMARI":   "கன்னியாகுமரி",
    "THOOTHUKUDI":     "தூத்துக்குடி",
    "TIRUVANNAMALAI":  "திருவண்ணாமலை",
    "CUDDALORE":       "கடலூர்",
    "THIRUVALLUR":     "திருவள்ளூர்",
}
district_tamil_to_key = {
    v: k for k, v in district_tamil.items()}

crop_tamil = {
    "rice": "நெல்", "cotton": "பருத்தி",
    "coffee": "காபி", "maize": "மக்காச்சோளம்",
    "wheat": "கோதுமை", "sugarcane": "கரும்பு",
    "groundnut": "நிலக்கடலை",
    "banana": "வாழை", "mango": "மாம்பழம்",
    "coconut": "தேங்காய்", "jute": "சணல்",
    "muskmelon": "முலாம்பழம்",
    "watermelon": "தர்பூசணி",
    "papaya": "பப்பாளி",
    "mothbeans": "மொச்சை",
    "kidneybeans": "ராஜ்மா",
    "chickpea": "கொண்டைக்கடலை",
    "blackgram": "உளுந்து",
    "mungbean": "பாசிப்பயறு",
    "lentil": "பருப்பு",
    "pigeonpeas": "துவரம்பருப்பு",
    "pomegranate": "மாதுளை",
    "orange": "ஆரஞ்சு",
    "apple": "ஆப்பிள்",
    "grapes": "திராட்சை",
}

# Maps the XGBoost model's crop labels onto the exact
# crop names used in the historical TN government
# datasets (Indian agri-statistics use different names
# for some pulses, e.g. chickpea = "Gram"). A value of
# None means that crop is not tracked in these district
# level datasets at all (e.g. coffee, muskmelon).
CROP_TO_DATASET = {
    'rice': 'Rice',
    'maize': 'Maize',
    'wheat': 'Wheat',
    'sugarcane': 'Sugarcane',
    'groundnut': 'Groundnut',
    'cotton': 'Cotton(lint)',
    'banana': 'Banana',
    'mango': 'Mango',
    'coconut': 'Coconut',
    'jute': 'Jute',
    'papaya': 'Papaya',
    'grapes': 'Grapes',
    'orange': 'Orange',
    'apple': 'Apple',
    'pomegranate': 'Pome Granet',
    'watermelon': 'Water Melon',
    'chickpea': 'Gram',
    'blackgram': 'Urad',
    'mungbean': 'Moong(Green Gram)',
    'pigeonpeas': 'Arhar/Tur',
    'muskmelon': None,
    'mothbeans': None,
    'kidneybeans': None,
    'coffee': None,
    'lentil': None,
}

# The two government crop-production datasets (district-level) spell
# these two districts differently from every other file in this
# project (soil table, geojson, district_coords above). Without this
# alias, filtering yield_hist/area_hist by district silently returns
# an empty DataFrame for these two districts - the bug behind the
# blank "Most-grown crops" / "Total area trend" charts.
HISTORY_DISTRICT_ALIAS = {
    "TIRUCHIRAPALLI": "TIRUCHIRAPPALLI",
    "THOOTHUKUDI": "TUTICORIN",
}


def history_district_name(district):
    """Translate an app-canonical district key into the spelling used
    inside the historical crop-production CSVs."""
    return HISTORY_DISTRICT_ALIAS.get(district, district)


@st.cache_data
def load_district_geojson():
    with open(
            'data/geo/tamil_nadu_districts.geojson',
            'r', encoding='utf-8') as f:
        geo = json.load(f)
    for feat in geo['features']:
        key = feat['properties'].get('district_key')
        feat['properties']['district_label_ta'] = (
            district_tamil.get(key, 'சென்னை'))
        feat['properties']['district_label_en'] = (
            key.title() if key else 'Chennai')
    return geo


@st.cache_data
def load_history_data():
    yield_hist = pd.read_csv(
        'data/TamilNadu_Agriculture_Dataset/'
        'Tamilnadu agriculture yield data.csv')
    yield_hist['District_Name'] = (
        yield_hist['District_Name'].str.strip())

    area_hist = pd.read_csv(
        'data/TamilNadu_Agriculture_Dataset/'
        'Tamilnadu Crop-Production.csv')
    area_hist['District'] = (
        area_hist['District'].str.strip())
    area_hist['Crop'] = area_hist['Crop'].str.strip()
    area_hist['Season'] = area_hist['Season'].str.strip()

    return yield_hist, area_hist


@st.cache_data
def load_statewide_season_data():
    """State-wide, exact-number paddy season area (2010-11 to 2019-20),
    parsed from the government Season & Crop Report table
    (crop_production_history.csv) into a clean derived CSV. This is a
    cleaner, more recent corroboration of the district-level % shift
    computed in compute_season_shift() - both independently show the
    same rising-Navarai / eroding-Samba pattern."""
    df = pd.read_csv(
        'data/TamilNadu_Agriculture_Dataset/'
        'paddy_season_area_statewide_2010_2020.csv')
    return df


def compute_season_shift(area_hist, district):
    """Year-by-year % share of this district's rice area sown in each
    traditional season (Kuruvai/Autumn, Samba/Winter, Navarai/Summer),
    1998-2017. This is the district-specific 'then vs now' evidence
    behind the seasonal-shift study."""
    hist_district = history_district_name(district)
    sub = area_hist[
        (area_hist['District'] == hist_district) &
        (area_hist['Crop'] == 'Rice') &
        (area_hist['Year'] >= 1998)]
    if sub.empty:
        return None

    piv = sub.groupby(['Year', 'Season'])['Area'].sum().unstack(fill_value=0)
    for s in ['Autumn', 'Winter', 'Summer']:
        if s not in piv.columns:
            piv[s] = 0.0
    piv = piv[['Autumn', 'Winter', 'Summer']]

    totals = piv.sum(axis=1)
    pct = piv.div(totals.replace(0, np.nan), axis=0) * 100
    pct = pct.dropna(how='all')
    if len(pct) < 6:
        return None
    return pct.reset_index()


# Tamil names for the (broader) set of crop names that appear in the
# government area-statistics dataset - this is a different, larger
# vocabulary than crop_tamil above (which only covers the XGBoost
# model's 22 output labels), since a district's "signature crop" can
# be any crop tracked in that dataset, not just one the model
# recommends.
crop_tamil_extended = {
    "Arhar/Tur": "துவரம் பருப்பு", "Bajra": "கம்பு", "Banana": "வாழை",
    "Black pepper": "மிளகு", "Cardamom": "ஏலக்காய்",
    "Cashewnut": "முந்திரி", "Castor seed": "ஆமணக்கு",
    "Coriander": "கொத்தமல்லி", "Cotton": "பருத்தி",
    "Dry chillies": "காய்ந்த மிளகாய்", "Dry ginger": "சுக்கு",
    "Garlic": "பூண்டு", "Gram": "கொண்டைக்கடலை",
    "Groundnut": "நிலக்கடலை", "Horse-gram": "கொள்ளு",
    "Jowar": "சோளம்", "Maize": "மக்காச்சோளம்",
    "Moong(Green Gram)": "பாசிப்பயறு", "Onion": "வெங்காயம்",
    "Potato": "உருளைக்கிழங்கு", "Ragi": "கேழ்வரகு",
    "Rapeseed and Mustard": "கடுகு", "Rice": "நெல்",
    "Sesamum": "எள்", "Small millets": "சிறுதானியங்கள்",
    "Soyabean": "சோயாபீன்", "Sugarcane": "கரும்பு",
    "Sunflower": "சூரியகாந்தி", "Sweet potato": "சர்க்கரைவள்ளிக்கிழங்கு",
    "Tapioca": "மரவள்ளிக்கிழங்கு", "Tobacco": "புகையிலை",
    "Turmeric": "மஞ்சள்", "Urad": "உளுந்து", "Wheat": "கோதுமை",
}


def crop_display_extended(crop_name, lang):
    if lang == 'ta':
        return crop_tamil_extended.get(crop_name, crop_name)
    return crop_name


def district_display(district, lang):
    if lang == 'ta':
        return district_tamil.get(district, district)
    return district.title()


# ============================================
# REAL DISTRICT-LEVEL YIELD (replaces a hardcoded placeholder)
# ============================================
# Sanity band for Production/Area ratios. The raw government dataset
# mixes units across crop categories (a handful of rows report
# production in units other than tonnes), so an unbounded ratio can
# come out at implausible values (seen as high as ~24,000 t/ha on a
# few outlier rows). Anything outside this band is treated as a unit
# inconsistency in the source data rather than shown as a real yield.
PLAUSIBLE_YIELD_RANGE = (0.05, 200.0)


def compute_district_crop_yield(yield_hist, district, dataset_crop):
    """Real historical average yield (t/ha) for one crop in one district,
    computed directly from Production/Area in the government dataset
    (Tamilnadu agriculture yield data.csv), instead of a fixed guess.
    Uses the median of each year's ratio (robust to a single anomalous
    year) rather than pooling all Production/Area together. Returns
    (yield_t_per_ha, years_used) or None if there isn't enough
    reliable data to support a number."""
    if not dataset_crop:
        return None
    hist_district = history_district_name(district)
    rows = yield_hist[
        (yield_hist['District_Name'] == hist_district) &
        (yield_hist['Crop'] == dataset_crop) &
        (yield_hist['Area'] > 0)].dropna(subset=['Production'])
    if rows.empty:
        return None

    ratios = rows['Production'] / rows['Area']
    estimate = ratios.median() if len(ratios) >= 3 else ratios.mean()

    lo, hi = PLAUSIBLE_YIELD_RANGE
    if not (lo < estimate < hi):
        return None
    return round(float(estimate), 2), int(rows['Crop_Year'].nunique())


# ============================================
# DISTRICT "SIGNATURE CROP" (specialization, not just biggest crop)
# ============================================
# A handful of catch-all rows in the government dataset aren't a real
# crop a district could be "known for" - excluded from the
# specialization calculation below.
SIGNATURE_CROP_EXCLUDE = {
    'Fodder Crops', 'Other Cereals and Millets', 'Other Food Crops',
    'Other Non Food Crops', 'Other Oilseeds', 'Other Pulses',
    'Total foodgrain',
}
# Minimum cumulative area (hectares, summed across all years on record)
# for a crop to be considered a district's specialty rather than noise
# from a handful of experimental-plot-sized rows.
SIGNATURE_CROP_MIN_AREA = 2000

HISTORY_TO_APP_DISTRICT = {v: k for k, v in HISTORY_DISTRICT_ALIAS.items()}


def _to_app_district(hist_district):
    return HISTORY_TO_APP_DISTRICT.get(hist_district, hist_district)


@st.cache_data
def compute_all_signature_crops(area_hist):
    """For every district, compute two distinct, honest facts rather
    than collapsing them into one "signature crop" label:

    - dominant_crop: the crop with the single largest cultivated area
      in that district - this is what a district is actually "known
      for" in the everyday sense (e.g. Tirunelveli -> Rice, matching
      the district's own name, "Thiru-Nel-Veli" / sacred paddy hedge).

    - specialty_crop: a location-quotient specialization index - how
      many times more of a crop's area this district holds relative
      to its share of Tamil Nadu overall. This surfaces a *different*,
      also-real signal (e.g. Tirunelveli also grows disproportionately
      more onion than other districts do), but it is not the same
      claim as "this is the district's famous crop" and can disagree
      with common knowledge - so it's kept as a separate, clearly
      labeled fact instead of overwriting the dominant crop.

    Returns {app_district_key: {
        'dominant_crop': str, 'dominant_area': float,
        'specialty_crop': str or None, 'specialty_lq': float or None,
    }}."""
    df = area_hist[~area_hist['Crop'].isin(SIGNATURE_CROP_EXCLUDE)]
    state_crop_total = df.groupby('Crop')['Area'].sum()
    state_total = df['Area'].sum()

    results = {}
    for hist_dist, grp in df.groupby('District'):
        app_dist = _to_app_district(hist_dist)
        if app_dist not in district_coords:
            continue  # skip Chennai / anything outside the 31 ag. districts
        dist_total = grp['Area'].sum()
        dist_crop = grp.groupby('Crop')['Area'].sum()
        if dist_crop.empty:
            continue

        dominant_crop = dist_crop.idxmax()

        specialty_crop, specialty_lq = None, None
        candidates = dist_crop[dist_crop >= SIGNATURE_CROP_MIN_AREA]
        if not candidates.empty:
            lq = ((candidates / dist_total) /
                  (state_crop_total.loc[candidates.index] / state_total))
            # Require genuine over-representation (LQ > 1) - otherwise
            # a district with no real specialty could get "labeled"
            # with a crop it actually grows *less* of than average.
            lq = lq[lq > 1.0]
            if not lq.empty:
                specialty_crop = lq.idxmax()
                specialty_lq = round(float(lq.loc[specialty_crop]), 2)

        results[app_dist] = {
            'dominant_crop': dominant_crop,
            'dominant_area': float(dist_crop.loc[dominant_crop]),
            'specialty_crop': specialty_crop,
            'specialty_lq': specialty_lq,
        }
    return results


# ============================================
# OFFICIALLY RECOGNIZED SPECIALTY (Geographical Indication tags)
# ============================================
# Unlike dominant_crop/specialty_crop above (both derived purely from
# cultivated area statistics), this is a genuine "known for" signal:
# products the Government of India's GI Registry has formally
# recognized as a named regional specialty, regardless of how much
# farmland they actually occupy (e.g. Madurai Malli/jasmine is a tiny
# fraction of Madurai's cropped area, but it is the product Madurai is
# actually famous for). Source: Tamil Nadu's 14 registered
# agricultural GI products (GI Registry of India / DPIIT; compiled
# list via NABARD-MABIF, cross-checked per product against the GI
# Registry's own documentation and district-government GI pages).
# This list is necessarily incomplete - only 9 of 31 districts have a
# registered agricultural GI product as of this writing; the rest
# genuinely have none, which is shown honestly rather than guessed at.
DISTRICT_GI_PRODUCTS = {
    'KANNIYAKUMARI': [
        'Eathomozhy Tall Coconut', 'Kanyakumari Clove',
        'Kanyakumari Matti Banana'],
    'THE NILGIRIS': ['Nilgiri Tea (Orthodox)'],
    'DINDIGUL': [
        'Virupakshi Hill Banana', 'Sirumalai Hill Banana',
        'Kodaikanal Malai Poondu (Garlic)'],
    'MADURAI': ['Madurai Malli (Jasmine)', 'Sholavandan Vetrilai (Betel Leaf)'],
    'ERODE': ['Erode Manjal (Turmeric)'],
    'VELLORE': ['Vellore Spiny Brinjal'],
    'THOOTHUKUDI': ['Authoor Vetrilai (Betel Leaf)'],
    'THENI': ['Cumbum Panneer Grapes'],
    'RAMANATHAPURAM': ['Ramanathapuram Mundu Chilli'],
}


def get_gi_products(district):
    """Officially GI-registered agricultural specialty product(s) for
    this district, or an empty list if none is registered."""
    return DISTRICT_GI_PRODUCTS.get(district, [])


def compute_signature_crop_trend(area_hist, district, crop_name):
    """Year-by-year cultivated area for one specific crop in one
    district - the 'then vs now' cultivation-volume comparison for a
    district's signature crop that the guide asked for (how much of
    the district's famous crop is grown now vs in the past)."""
    hist_district = history_district_name(district)
    sub = area_hist[
        (area_hist['District'] == hist_district) &
        (area_hist['Crop'] == crop_name)]
    if sub.empty:
        return None
    yearly = sub.groupby('Year')['Area'].sum().reset_index()
    if len(yearly) < 6:
        return None
    return yearly

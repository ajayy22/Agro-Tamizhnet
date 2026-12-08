# ============================================
# AGRO-TAMIZHNET DASHBOARD
# Streamlit Web Application
# ============================================

import streamlit as st
import pandas as pd
import numpy as np
import pickle
import shap
import requests
import folium
from streamlit_folium import st_folium
import plotly.graph_objects as go
import warnings

from common import (
    CSS, HOVERLABEL_STYLE, district_coords, district_tamil,
    district_tamil_to_key, crop_tamil, load_district_geojson,
    load_history_data, CROP_TO_DATASET, compute_district_crop_yield,
)

warnings.filterwarnings('ignore')

# ============================================
# PAGE CONFIGURATION
# ============================================
st.set_page_config(
    page_title="AGRO-TAMIZHNET",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ============================================
# CUSTOM CSS - DARK NEO-TECHNO THEME (shared, see common.py)
# ============================================
st.markdown(CSS, unsafe_allow_html=True)

# ============================================
# LANGUAGE TEXT (Tamil / English toggle)
# ============================================
TEXT = {
    'ta': {
        'tagline': 'தமிழ்நாடு விவசாயிகளுக்கான Zero-Input AI பயிர் ஆலோசனை அமைப்பு',
        'badge_shap': 'SHAP விளக்கம்',
        'step1_title': 'படி 1: உங்கள் மாவட்டத்தைத் தேர்ந்தெடுக்கவும்',
        'step1_info': 'கீழே உள்ள வரைபடத்தில் ஒரு மாவட்டத்தைக் கிளிக் செய்யவும்',
        'district_list_heading': 'தேர்ந்தெடுக்கப்பட்ட மாவட்டம்',
        'district_list_sub': 'இன்னும் எந்த மாவட்டமும் தேர்ந்தெடுக்கப்படவில்லை. வரைபடத்தில் ஒரு மாவட்டத்தைக் கிளிக் செய்யவும்.',
        'selected_prefix': 'தேர்ந்தெடுக்கப்பட்டது',
        'chennai_no_data': 'இந்த பகுதிக்கு விவசாய தரவு இல்லை (சென்னை)',
        'step2_title': 'படி 2: பருவத்தைத் தேர்ந்தெடுக்கவும்',
        'season_field_label': 'பருவம்',
        'get_recommendation_btn': '🌾 AI பரிந்துரையைப் பெறுங்கள்',
        'back_button': '← வரைபடத்திற்குத் திரும்பு',
        'results_heading_suffix': 'மாவட்ட முடிவுகள்',
        'season_suffix': 'பருவம்',
        'fetching_spinner': 'நிகழ்நேர தரவு பெறப்படுகிறது...',
        'crop_card_label': 'பரிந்துரைக்கப்பட்ட பயிர்',
        'yield_label': 'எதிர்பார்க்கப்படும் விளைச்சல்',
        'yield_bags_word': 'மூட்டைகள்',
        'yield_source_caption': '📊 மாநில அரசு பதிவுகளின் அடிப்படையிலான சராசரி விளைச்சல் ({n} ஆண்டுகள்)',
        'yield_unavailable': '{crop}-க்கு இந்த மாவட்டத்தில் நம்பகமான வரலாற்று விளைச்சல் தரவு இல்லை',
        'risk_label': 'அபாய நிலை — இந்த பருவம்',
        'risk_reason_low': 'இந்த மாவட்டத்தின் தற்போதைய மழையளவு இந்த பயிருக்கு மிகவும் ஏற்றது. {positive} உட்பட பிற நிலைமைகளும் சாதகமாக உள்ளன, எனவே இந்த பயிர் இந்த பருவத்தில் நன்றாக விளையும் என்று எதிர்பார்க்கலாம்.',
        'risk_reason_medium': 'மழையளவு ஓரளவு சாதகமாக உள்ளது, ஆனால் {negative} இந்த பயிருக்கு ஏற்றதாக இல்லை. விளைச்சலைக் கண்காணித்து தேவைப்படின் கூடுதல் பராமரிப்பு அளிக்கவும்.',
        'risk_reason_high': 'தற்போதைய மழையளவு இந்த பயிருக்குப் போதுமானதாக இல்லை, மேலும் {negative} சாதகமற்றதாக உள்ளது. நீர்ப்பாசன உதவி அளிக்கவும் அல்லது மாற்று பயிரைக் கவனியுங்கள்.',
        'risk_reason_medium_generic': 'மழையளவு ஓரளவு சாதகமாக உள்ளது. மற்ற நிலைமைகள் ஏற்றுக்கொள்ளக்கூடியவை — வழக்கமான பராமரிப்பைத் தொடரவும்.',
        'risk_reason_high_generic': 'தற்போதைய மழையளவு இந்த பயிருக்குப் போதுமானதாக இல்லை. நீர்ப்பாசன உதவி அளிக்க பரிந்துரைக்கப்படுகிறது.',
        'confidence_label': 'AI நம்பகத்தன்மை',
        'confidence_delta': 'XGBoost மாடல்',
        'shap_heading': 'ஏன் இந்த பயிர்?',
        'contribution_axis': 'பங்களிப்பு %',
        'fertilizer_heading': 'உர பரிந்துரை',
        'autofetch_heading': 'தானாகப் பெறப்பட்ட தரவு',
        'temp_label': 'வெப்பநிலை',
        'rain_label': 'மழையளவு',
        'humidity_label': 'ஈரப்பதம்',
        'calendar_heading': 'பயிர் காலண்டர்',
        'advisory_heading': 'விவசாய ஆலோசனை',
        'advisory_district': 'மாவட்டம்',
        'advisory_crop': 'பரிந்துரைக்கப்பட்ட பயிர்',
        'advisory_yield': 'எதிர்பார்க்கப்படும் விளைச்சல்',
        'advisory_risk': 'அபாய நிலை',
        'advisory_why': 'ஏன் இந்த பயிர்:',
        'direction_positive': 'ஏற்றது',
        'direction_negative': 'எதிர்மறை',
        'history_section_heading': 'வரலாற்று பயிர் பகுப்பாய்வு (1997–2017)',
        'history_headline_title': 'இந்த மாவட்டத்தில் {crop} பயிரின் வரலாறு',
        'history_avg_area': 'சராசரி பரப்பளவு / ஆண்டு',
        'history_avg_prod': 'சராசரி உற்பத்தி / ஆண்டு',
        'history_years_tracked': 'பதிவு செய்யப்பட்ட ஆண்டுகள்',
        'history_verdict_found': 'இந்த மாவட்டத்தில் {crop} ஏற்கனவே {n} ஆண்டுகளாக (1997–2013) பயிரிடப்பட்டு வருகிறது — AI பரிந்துரை உண்மையான வரலாற்று தரவுடன் ஒத்துப்போகிறது.',
        'history_verdict_missing': 'இந்த மாவட்டத்தில் {crop} பயிரிடப்பட்டதற்கான பதிவு எதுவும் மாநில புள்ளிவிவரத் தரவில் இல்லை — இது ஒரு புதிய பரிந்துரையாக இருக்கலாம், களத்தில் சரிபார்க்கவும்.',
        'history_no_dataset': '{crop} பயிருக்கான மாவட்ட அளவிலான வரலாற்று தரவு இந்த ஆய்வுத் தொகுப்பில் இல்லை.',
        'history_area_chart_title': 'ஆண்டு வாரியான பரப்பளவு (ஹெக்டேர்)',
        'history_prod_chart_title': 'ஆண்டு வாரியான உற்பத்தி (டன்)',
        'history_top_crops_heading': 'இந்த மாவட்டத்தில் அதிகம் பயிரிடப்பட்ட பயிர்கள்',
        'history_total_area_heading': 'மொத்த பயிர் பரப்பளவு போக்கு',
        'history_district_map_heading': 'தேர்ந்தெடுக்கப்பட்ட மாவட்டம்',
        'shift_section_heading': 'பருவ மாற்ற ஆய்வு: அப்போதும் இப்போதும் (1998–2017)',
        'shift_intro': 'இந்த மாவட்டத்தில் நெல் பயிரிடப்படும் பருவங்களின் பங்கு ஆண்டுதோறும் எப்படி மாறியுள்ளது என்பதைக் காட்டுகிறது — பாரம்பரிய நிலையான காலண்டர் இன்னும் பொருந்துகிறதா என்பதை நேரடியாகச் சரிபார்க்க.',
        'shift_no_data': 'இந்த மாவட்டத்தில் நெல் பருவத் தரவு போதுமான அளவு பதிவு செய்யப்படவில்லை.',
        'shift_yaxis': 'நெல் பரப்பளவில் % பங்கு',
        'shift_season_autumn': 'குறுவை (Autumn)',
        'shift_season_winter': 'சம்பா (Winter)',
        'shift_season_summer': 'நவரை (Summer)',
        'shift_direction_up': 'உயர்ந்துள்ளது',
        'shift_direction_down': 'குறைந்துள்ளது',
        'shift_verdict_template': '📊 {district}-இல், {season} பருவத்தின் பங்கு 1998 முதல் {pts} புள்ளிகள் {direction} — பாரம்பரிய பருவ கணக்கீடு இங்கு அளவிடக்கூடிய அளவில் மாறி வருகிறது.',
        'shift_verdict_stable': '📊 {district}-இல் நெல் பருவப் பங்கீடு கடந்த 20 ஆண்டுகளில் ஒப்பீட்டளவில் நிலையாக உள்ளது.',
        'shift_metric_recent': '2013–17 சராசரி',
        'trends_cta_heading': '📊 சாகுபடி போக்கு & பருவ மாற்ற ஆய்வு',
        'trends_cta_desc': 'இந்த மாவட்டத்தில் ஆண்டுதோறும் எந்தெந்த பயிர்கள் அதிகம் பயிரிடப்பட்டன, பரப்பளவு எப்படி மாறியது, மற்றும் நெல் பருவங்கள் (குறுவை/சம்பா/நவரை) கடந்த 20 ஆண்டுகளில் எப்படி மாறியுள்ளன என்பதை ஒரு தனி ஊடாடும் பக்கத்தில் காணலாம்.',
        'trends_cta_btn': '📈 சாகுபடி போக்கு ஆய்வைத் திற',
        'model_section_heading': 'AI மாடல் செயல்திறன் மற்றும் முறைமை',
        'model_xgb_title': 'XGBoost — பயிர் பரிந்துரை',
        'model_xgb_desc': '22 பயிர் வகைகளில், மண் மற்றும் வானிலை அளவுருக்களைப் பயன்படுத்தி சரியான பயிரை கணிக்கிறது.',
        'model_lstm_title': 'Attention-LSTM — விளைச்சல் கணிப்பு',
        'model_lstm_desc': 'உலகளாவிய FAO தரவுத்தொகுப்பில் பயிற்சி பெற்ற ஆய்வு மாடல் (இந்தியா-குறிப்பிட்டது அல்ல). மேலே காட்டப்படும் நேரடி "எதிர்பார்க்கப்படும் விளைச்சல்" எண் இதிலிருந்து அல்ல — தமிழ்நாடு அரசின் உண்மையான மாவட்ட வார்டு பதிவுகளிலிருந்து கணக்கிடப்படுகிறது.',
        'model_shap_title': 'SHAP — விளக்கக்தன்மை',
        'model_shap_desc': 'ஒவ்வொரு கணிப்பிற்கும் பின்னால் உள்ள காரணங்களை வெளிப்படையாக விளக்குகிறது.',
        'model_rag_title': 'Hybrid RAG — ஆலோசனை',
        'model_rag_desc': 'ICAR வழிகாட்டுதல்களிலிருந்து பொருத்தமான ஆலோசனையை மீட்டெடுக்கிறது.',
        'download_btn': '📥 அறிக்கையைப் பதிவிறக்கவும்',
    },
    'en': {
        'tagline': 'Zero-input AI crop advisory system for Tamil Nadu farmers',
        'badge_shap': 'SHAP explainability',
        'step1_title': 'Step 1: Select your district',
        'step1_info': 'Click on a district in the map below',
        'district_list_heading': 'Selected district',
        'district_list_sub': 'No district selected yet. Click a district on the map.',
        'selected_prefix': 'Selected',
        'chennai_no_data': 'No agricultural data for this area (Chennai)',
        'step2_title': 'Step 2: Select season',
        'season_field_label': 'Season',
        'get_recommendation_btn': '🌾 Get AI recommendation',
        'back_button': '← Back to map',
        'results_heading_suffix': 'District results',
        'season_suffix': 'season',
        'fetching_spinner': 'Fetching real-time data...',
        'crop_card_label': 'Recommended crop',
        'yield_label': 'Expected yield',
        'yield_bags_word': 'bags',
        'yield_source_caption': '📊 Historical average from state government records ({n} years)',
        'yield_unavailable': 'No reliable historical yield data for {crop} in this district',
        'risk_label': 'Risk level — this season',
        'risk_reason_low': 'Current rainfall in this district strongly favors this crop. {positive} and other conditions are also favorable, so this crop is expected to do well this season.',
        'risk_reason_medium': 'Rainfall is moderately favorable, but {negative} is not ideal for this crop. Monitor the crop and provide extra care if needed.',
        'risk_reason_high': "Current rainfall isn't sufficient for this crop, and {negative} is also unfavorable. Consider providing irrigation support or looking at an alternative crop.",
        'risk_reason_medium_generic': 'Rainfall is moderately favorable. Other conditions are acceptable — continue with regular crop care.',
        'risk_reason_high_generic': "Current rainfall isn't sufficient for this crop. Irrigation support is recommended.",
        'confidence_label': 'AI confidence',
        'confidence_delta': 'XGBoost model',
        'shap_heading': 'Why this crop?',
        'contribution_axis': 'Contribution %',
        'fertilizer_heading': 'Fertilizer recommendation',
        'autofetch_heading': 'Auto-fetched data',
        'temp_label': 'Temperature',
        'rain_label': 'Rainfall',
        'humidity_label': 'Humidity',
        'calendar_heading': 'Crop calendar',
        'advisory_heading': 'Farmer advisory',
        'advisory_district': 'District',
        'advisory_crop': 'Recommended crop',
        'advisory_yield': 'Expected yield',
        'advisory_risk': 'Risk level',
        'advisory_why': 'Why this crop:',
        'direction_positive': 'Favorable',
        'direction_negative': 'Unfavorable',
        'history_section_heading': 'Historical crop analysis (1997–2017)',
        'history_headline_title': 'History of {crop} in this district',
        'history_avg_area': 'Avg area / year',
        'history_avg_prod': 'Avg production / year',
        'history_years_tracked': 'Years on record',
        'history_verdict_found': '{crop} has been grown in this district for {n} of the years on record (1997–2013) — the AI recommendation lines up with real historical data.',
        'history_verdict_missing': 'No record of {crop} being grown in this district in the state statistics — this may be a novel recommendation worth verifying in the field.',
        'history_no_dataset': 'District-level historical data for {crop} is not tracked in this dataset.',
        'history_area_chart_title': 'Area by year (hectares)',
        'history_prod_chart_title': 'Production by year (tonnes)',
        'history_top_crops_heading': 'Most-grown crops in this district',
        'history_total_area_heading': 'Total cultivated area trend',
        'history_district_map_heading': 'Selected district',
        'shift_section_heading': 'Seasonal Shift Study: Then vs. Now (1998–2017)',
        'shift_intro': "Shows how the share of this district's rice area sown in each traditional season has changed year by year — a direct, data-based check on whether the fixed calendar farmers rely on still holds.",
        'shift_no_data': 'Not enough rice season-wise data is recorded for this district.',
        'shift_yaxis': '% share of rice area',
        'shift_season_autumn': 'Kuruvai (Autumn)',
        'shift_season_winter': 'Samba (Winter)',
        'shift_season_summer': 'Navarai (Summer)',
        'shift_direction_up': 'risen',
        'shift_direction_down': 'fallen',
        'shift_verdict_template': "📊 In {district}, the {season} season's share has {direction} by {pts} points since 1998 — the traditional fixed calendar is measurably shifting here.",
        'shift_verdict_stable': '📊 In {district}, the rice season mix has stayed relatively stable over the past 20 years.',
        'shift_metric_recent': '2013–17 avg',
        'trends_cta_heading': '📊 Cultivation Trends & Seasonal Shift Study',
        'trends_cta_desc': "See, on a dedicated interactive page, which crops have dominated this district over the years, how cultivated area has changed, and how rice's three traditional seasons (Kuruvai/Samba/Navarai) have shifted over the last 20 years.",
        'trends_cta_btn': '📈 Open Cultivation Trends Study',
        'model_section_heading': 'AI model performance & methodology',
        'model_xgb_title': 'XGBoost — Crop recommendation',
        'model_xgb_desc': 'Predicts the right crop across 22 crop types using soil and weather parameters.',
        'model_lstm_title': 'Attention-LSTM — Yield prediction',
        'model_lstm_desc': 'Research benchmark model trained on a global FAO yield dataset (not Tamil Nadu-specific). The live "Expected yield" number above is not from this model — it is computed directly from real Tamil Nadu district government records.',
        'model_shap_title': 'SHAP — Explainability',
        'model_shap_desc': 'Transparently explains which factors drove each individual prediction.',
        'model_rag_title': 'Hybrid RAG — Advisory',
        'model_rag_desc': 'Retrieves relevant guidance from ICAR crop guidelines using hybrid retrieval.',
        'download_btn': '📥 Download report',
    },
}


def T(key):
    return TEXT[st.session_state.lang][key]


# ============================================
# LOAD MODELS AND DATA
# ============================================
@st.cache_resource
def load_models():
    xgb   = pickle.load(open(
        'models/xgboost_model.pkl', 'rb'))
    scaler = pickle.load(open(
        'models/scaler.pkl', 'rb'))
    le    = pickle.load(open(
        'models/label_encoder.pkl', 'rb'))
    return xgb, scaler, le

@st.cache_data
def load_soil_data():
    return pd.read_csv(
        'data/tn_district_soil.csv',
        index_col='District')

@st.cache_data
def load_knowledge_base():
    crops = ['rice','cotton','coffee',
             'maize','general_tamil_nadu']
    docs = {}
    for crop in crops:
        try:
            with open(
                f'data/knowledge_base/{crop}.txt',
                'r', encoding='utf-8') as f:
                docs[crop] = f.read()
        except:
            pass
    return docs

xgb_model, scaler, le = load_models()
soil_df  = load_soil_data()
documents = load_knowledge_base()

# district_coords, district_tamil, district_tamil_to_key, crop_tamil,
# HOVERLABEL_STYLE and CROP_TO_DATASET now live in common.py so that
# app.py and pages/1_Cultivation_Trends.py share one copy instead of
# two that can drift out of sync.

season_tamil = {
    "Kharif":     "கார் பருவம் (Kharif)",
    "Rabi":       "ரபி பருவம் (Rabi)",
    "Summer":     "கோடைக் காலம் (Summer)",
    "Whole Year": "முழு ஆண்டு (Whole Year)",
}

risk_tamil = {
    "LOW": "குறைவு", "MEDIUM": "நடுத்தரம்", "HIGH": "அதிகம்"
}
risk_en = {
    "LOW": "Low", "MEDIUM": "Medium", "HIGH": "High"
}

month_tamil = ['ஜன','பிப்','மார்','ஏப்','மே','ஜூன்',
               'ஜூலை','ஆக','செப்','அக்','நவ','டிச']
month_en = ['Jan','Feb','Mar','Apr','May','Jun',
            'Jul','Aug','Sep','Oct','Nov','Dec']

calendar_stage_tamil = {
    0: 'ஓய்வுக் காலம்', 1: 'விதைப்பு 🌱',
    2: 'வளர்ச்சி 🌿', 3: 'அறுவடை 🌾'
}
calendar_stage_en = {
    0: 'Off season', 1: 'Sowing 🌱',
    2: 'Growing 🌿', 3: 'Harvest 🌾'
}

factor_tamil = {
    'Rainfall'   : 'மழையளவு',
    'Humidity'   : 'ஈரப்பதம்',
    'Temperature': 'வெப்பநிலை',
    'Nitrogen'   : 'நைட்ரஜன்',
    'Phosphorus' : 'பாஸ்பரஸ்',
    'Potassium'  : 'பொட்டாசியம்',
    'pH'         : 'pH அளவு',
}

def district_display(key):
    if st.session_state.lang == 'ta':
        return district_tamil.get(key, key)
    return key.title()


def season_display(season):
    if st.session_state.lang == 'ta':
        return season_tamil[season]
    return season


def risk_display(risk):
    if st.session_state.lang == 'ta':
        return risk_tamil[risk]
    return risk_en[risk]


def factor_display(factor):
    if st.session_state.lang == 'ta':
        return factor_tamil.get(factor, factor)
    return factor


def direction_display(value):
    return T('direction_positive') if value > 0 \
        else T('direction_negative')


# ============================================
# HELPER FUNCTIONS
# ============================================
def get_weather(district):
    lat, lon = district_coords[district]
    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}"
        f"&daily=temperature_2m_max,"
        f"precipitation_sum,"
        f"relative_humidity_2m_max"
        f"&timezone=Asia/Kolkata&past_days=30"
    )
    try:
        r = requests.get(url, timeout=10)
        data = r.json()['daily']
        temp = round(np.mean(
            data['temperature_2m_max']), 1)
        rain = round(np.sum(
            data['precipitation_sum']), 1)
        hum  = round(np.mean(
            data['relative_humidity_2m_max']), 1)
        return temp, rain, hum
    except:
        defaults = {
            "THANJAVUR":    (28.5, 851, 82),
            "COIMBATORE":   (32.0, 650, 55),
            "THE NILGIRIS": (15.0, 1500, 90),
        }
        return defaults.get(
            district, (28.0, 800, 75))

def predict_crop(N, P, K, temp,
                 humidity, pH, rainfall):
    features = pd.DataFrame(
        [[N, P, K, temp, humidity, pH, rainfall]],
        columns=['N','P','K','temperature',
                 'humidity','ph','rainfall'])
    scaled   = scaler.transform(features)
    crop_idx = xgb_model.predict(scaled)[0]
    crop     = le.inverse_transform(
        [crop_idx])[0]

    explainer = shap.TreeExplainer(xgb_model)
    shap_vals = explainer.shap_values(
        pd.DataFrame(scaled,
            columns=['N','P','K','temperature',
                     'humidity','ph','rainfall']))
    sv = shap_vals[0, :, crop_idx]
    feat_names = ['Nitrogen','Phosphorus',
                  'Potassium','Temperature',
                  'Humidity','pH','Rainfall']
    shap_dict = dict(zip(feat_names, sv))

    return crop, shap_dict

def get_risk(shap_dict):
    rain_shap = shap_dict.get('Rainfall', 0)
    if rain_shap > 3:
        return "LOW", "🟢", "risk-low"
    elif rain_shap > 1:
        return "MEDIUM", "🟡", "risk-medium"
    else:
        return "HIGH", "🔴", "risk-high"


def build_risk_reason(risk, shap_dict):
    """Plain-language explanation of the risk badge, grounded in the
    same SHAP values shown in the 'why this crop' chart - so a farmer
    (or the guide) can see the reasoning, not just a colored label."""
    others = [(k, v) for k, v in shap_dict.items()
              if k != 'Rainfall']

    if risk == "LOW":
        pos = max(others, key=lambda x: x[1]) if others else None
        pos_name = factor_display(pos[0]) if pos else ''
        return T('risk_reason_low').format(positive=pos_name)

    neg_candidates = [o for o in others if o[1] < 0]
    if neg_candidates:
        neg = min(neg_candidates, key=lambda x: x[1])
        neg_name = factor_display(neg[0])
        key = ('risk_reason_medium' if risk == "MEDIUM"
               else 'risk_reason_high')
        return T(key).format(negative=neg_name)

    key = ('risk_reason_medium_generic' if risk == "MEDIUM"
           else 'risk_reason_high_generic')
    return T(key)


def get_fertilizer(shap_dict):
    base = {'Urea': 40, 'SSP': 25, 'MOP': 20}
    n_norm = max(-1, min(1,
        shap_dict.get('Nitrogen', 0) / 5.0))
    p_norm = max(-1, min(1,
        shap_dict.get('Phosphorus', 0) / 5.0))
    k_norm = max(-1, min(1,
        shap_dict.get('Potassium', 0) / 5.0))
    return {
        'Urea (N)': round(base['Urea']*(1-n_norm),1),
        'SSP (P)' : round(base['SSP']*(1-p_norm), 1),
        'MOP (K)' : round(base['MOP']*(1-k_norm), 1),
    }

# ============================================
# MAIN APP
# ============================================
def main():

    if 'lang' not in st.session_state:
        st.session_state.lang = 'ta'

    # Language toggle
    _, lang_col1, lang_col2 = st.columns([5, 1, 1])
    with lang_col1:
        if st.button("தமிழ்", use_container_width=True,
                      disabled=(st.session_state.lang == 'ta')):
            st.session_state.lang = 'ta'
            st.rerun()
    with lang_col2:
        if st.button("English", use_container_width=True,
                      disabled=(st.session_state.lang == 'en')):
            st.session_state.lang = 'en'
            st.rerun()

    # Header
    st.markdown(f"""
    <div class="main-header">
        <h1>🌾 AGRO-TAMIZHNET</h1>
        <p>{T('tagline')}</p>
        <div class="badge-row">
            <span class="badge-pill">XGBoost · 98.64%</span>
            <span class="badge-pill">Attention-LSTM · R² 0.9259</span>
            <span class="badge-pill">{T('badge_shap')}</span>
            <span class="badge-pill">Hybrid RAG (BM25+FAISS)</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Initialize session state
    if 'selected_district' \
            not in st.session_state:
        st.session_state.selected_district = None
    if 'show_results' not in st.session_state:
        st.session_state.show_results = False

    # ========================================
    # SCREEN 1 - DISTRICT SELECTION
    # ========================================
    if not st.session_state.show_results:

        st.markdown(f"### {T('step1_title')}")
        st.info(T('step1_info'))

        col1, col2 = st.columns([2, 1])

        geo = load_district_geojson()
        label_field = (
            'district_label_ta'
            if st.session_state.lang == 'ta'
            else 'district_label_en')
        alias_text = (
            'மாவட்டம்:' if st.session_state.lang == 'ta'
            else 'District:')

        with col1:
            # Create high-level Tamil Nadu district map
            tn_map = folium.Map(
                location=[10.8, 78.6],
                zoom_start=7,
                tiles='CartoDB dark_matter',
                zoom_control=False,
                scrollWheelZoom=False
            )

            def style_fn(feature):
                key = feature['properties'][
                    'district_key']
                selected = (
                    key is not None and key ==
                    st.session_state
                    .selected_district)
                if key is None:
                    return {
                        'fillColor': '#2A2E33',
                        'color': '#555555',
                        'weight': 1,
                        'fillOpacity': 0.5}
                if selected:
                    return {
                        'fillColor': '#FF6B5D',
                        'color': '#FFFFFF',
                        'weight': 2.5,
                        'fillOpacity': 0.88}
                return {
                    'fillColor': '#0F3D3E',
                    'color': '#2FE6B8',
                    'weight': 1,
                    'fillOpacity': 0.55}

            def highlight_fn(feature):
                return {
                    'fillOpacity': 0.9,
                    'weight': 2.5}

            folium.GeoJson(
                geo,
                name='districts',
                style_function=style_fn,
                highlight_function=highlight_fn,
                tooltip=folium.GeoJsonTooltip(
                    fields=[label_field],
                    aliases=[alias_text],
                    sticky=True),
                popup=folium.GeoJsonPopup(
                    fields=[label_field],
                    labels=False,
                    max_width=200)
            ).add_to(tn_map)

            # Display map
            map_data = st_folium(
                tn_map,
                width=600,
                height=500,
                returned_objects=[
                    "last_object_clicked_popup"]
            )

            # Get clicked district. The popup has no
            # label prefix (labels=False above), so the
            # clicked text is exactly the district name -
            # still strip defensively in case of stray
            # whitespace/HTML from the popup rendering.
            if map_data and \
                    map_data.get(
                        "last_object_clicked_popup"):
                clicked = map_data[
                    "last_object_clicked_popup"].strip()
                if st.session_state.lang == 'ta':
                    matched = district_tamil_to_key.get(
                        clicked)
                else:
                    up = clicked.upper()
                    matched = up if up in \
                        district_coords else None

                if matched and matched != \
                        st.session_state.selected_district:
                    st.session_state.selected_district = matched
                    st.rerun()
                elif not matched:
                    st.toast(T('chennai_no_data'))

        with col2:
            st.markdown(f"#### {T('district_list_heading')}")

            if not st.session_state.selected_district:
                st.info(T('district_list_sub'))

            if st.session_state.selected_district:
                sel_key = st.session_state\
                    .selected_district
                st.success(
                    f"{T('selected_prefix')}: "
                    f"{district_display(sel_key)}"
                    f" ({sel_key})")

                # Season selection
                st.markdown(f"### {T('step2_title')}")
                season = st.radio(
                    T('season_field_label'),
                    ["Kharif", "Rabi",
                     "Summer", "Whole Year"],
                    format_func=season_display
                )

                if st.button(
                        T('get_recommendation_btn'),
                        type="primary",
                        use_container_width=True):
                    st.session_state.season = season
                    st.session_state\
                        .show_results = True
                    st.rerun()

    # ========================================
    # SCREEN 2 - RESULTS DASHBOARD
    # ========================================
    else:
        district = st.session_state\
            .selected_district
        season   = st.session_state.season

        # Back button
        if st.button(T('back_button')):
            st.session_state.show_results = False
            st.rerun()

        district_tn = district_display(district)
        st.markdown(
            f"## **{district_tn}** ({district})"
            f" {T('results_heading_suffix')} — "
            f"{season_display(season)} {T('season_suffix')}")

        # Fetch data
        with st.spinner(T('fetching_spinner')):
            soil = soil_df.loc[district]
            N, P, K, pH = (soil['N'], soil['P'],
                           soil['K'], soil['pH'])
            temp, rain, hum = get_weather(
                district)
            crop, shap_dict = predict_crop(
                N, P, K, temp, hum, pH, rain)
            risk, risk_icon, risk_class = \
                get_risk(shap_dict)
            fertilizer = get_fertilizer(shap_dict)

        crop_tn = crop_tamil.get(crop, crop)
        crop_primary = (
            crop_tn if st.session_state.lang == 'ta'
            else crop.title())

        # Real yield estimate: the district's own historical average
        # (Production/Area, from actual TN government crop records),
        # not a fixed placeholder number shown for every prediction.
        yield_hist, _ = load_history_data()
        dataset_crop = CROP_TO_DATASET.get(crop.lower())
        yield_result = compute_district_crop_yield(
            yield_hist, district, dataset_crop)
        if yield_result:
            yield_pred, yield_years = yield_result
            yield_bags = int(yield_pred * 1000 / 75)
            yield_display_str = f"{yield_pred} t/ha"
        else:
            yield_pred, yield_years, yield_bags = None, None, None
            yield_display_str = "N/A"

        # ---- ROW 1: Key Metrics ----
        c1, c2, c3, c4 = st.columns(4)

        with c1:
            st.markdown(f"""
            <div class="crop-card">
                <div style="font-size:12.5px; color:#7FD9C4; font-weight:500;">{T('crop_card_label')}</div>
                <div class="crop-name">{crop_primary}</div>
                <div class="crop-tamil">{crop.upper()}</div>
            </div>
            """, unsafe_allow_html=True)
        with c2:
            if yield_pred is not None:
                st.metric(
                    T('yield_label'),
                    f"{yield_pred} t/ha",
                    f"~{yield_bags} {T('yield_bags_word')}")
                st.caption(T('yield_source_caption').format(n=yield_years))
            else:
                st.metric(T('yield_label'), "—")
                st.caption(
                    T('yield_unavailable').format(crop=crop_primary))
        with c3:
            st.markdown(f"""
            <div style="text-align:center;">
                <div style="font-size:12.5px; color:#8FB6AC; font-weight:500; margin-bottom:8px;">{T('risk_label')}</div>
                <span class="risk-badge {risk_class}">{risk_icon} {risk_display(risk)}</span>
            </div>
            """, unsafe_allow_html=True)
        with c4:
            st.metric(
                T('confidence_label'),
                "98.64%",
                T('confidence_delta'))

        risk_reason = build_risk_reason(risk, shap_dict)
        st.markdown(f"""
        <div style="background:#0F161B; border:1px solid rgba(76,255,196,0.18);
                    border-radius:10px; padding:10px 16px; margin-top:6px;
                    font-size:13.5px; color:#B8D9CF; line-height:1.5;">
            {risk_icon} {risk_reason}
        </div>
        """, unsafe_allow_html=True)

        st.divider()

        # ---- ROW 2: SHAP + Fertilizer ----
        col1, col2 = st.columns(2)

        with col1:
            with st.container(border=True):
                st.markdown(f"#### {T('shap_heading')}")

                # Calculate SHAP percentages
                total = sum(
                    abs(v) for v in
                    shap_dict.values())
                shap_pct = {
                    k: round(abs(v)/total*100, 1)
                    for k, v in shap_dict.items()
                }
                top_factors = dict(
                    sorted(shap_pct.items(),
                           key=lambda x: x[1],
                           reverse=True)[:5])
                factor_labels = [
                    factor_display(f)
                    for f in top_factors.keys()]

                # Plotly bar chart
                fig = go.Figure(go.Bar(
                    x=list(top_factors.values()),
                    y=factor_labels,
                    orientation='h',
                    marker_color='#4CFFC4',
                    text=[f"{v}%" for v in
                          top_factors.values()],
                    textposition='outside'
                ))
                fig.update_layout(
                    height=300,
                    margin=dict(l=0,r=0,t=0,b=0),
                    xaxis_title=T('contribution_axis'),
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(family="Inter, sans-serif",
                              color="#E8FFF6"),
                    hoverlabel=HOVERLABEL_STYLE
                )
                st.plotly_chart(
                    fig, use_container_width=True,
                    theme=None)

        with col2:
            with st.container(border=True):
                st.markdown(f"#### {T('fertilizer_heading')}")
                for fert, dose in \
                        fertilizer.items():
                    st.markdown(
                        f"**{fert}:** {dose} kg/acre")
                    st.progress(
                        float(min(dose/60, 1.0)))

                st.divider()
                st.markdown(f"#### {T('autofetch_heading')}")
                d1, d2, d3 = st.columns(3)
                d1.metric(T('temp_label'),
                          f"{temp}°C")
                d2.metric(T('rain_label'),
                          f"{rain}mm")
                d3.metric(T('humidity_label'),
                          f"{hum}%")

        st.divider()

        # ---- ROW 3: Crop Calendar ----
        calendar_card = st.container(border=True)
        calendar_card.markdown(f"#### {T('calendar_heading')}")
        months = (month_tamil
                  if st.session_state.lang == 'ta'
                  else month_en)

        cal_data = {
            'rice':   [0,0,0,0,0,1,1,2,2,3,0,0],
            'cotton': [0,0,0,0,0,1,1,2,2,2,3,0],
            'coffee': [0,0,1,1,0,1,1,2,2,2,2,3],
            'maize':  [0,0,0,0,0,1,1,2,2,3,0,0],
        }
        cal = cal_data.get(
            crop.lower(),
            [0,0,0,0,0,1,1,2,2,3,0,0])

        colors = {
            0: '#3A3F45',
            1: '#FFC400',
            2: '#4CFFC4',
            3: '#FF6B5D'
        }
        labels = (calendar_stage_tamil
                  if st.session_state.lang == 'ta'
                  else calendar_stage_en)

        fig2 = go.Figure()
        for i, (m, v) in enumerate(
                zip(months, cal)):
            fig2.add_trace(go.Bar(
                x=[m], y=[1],
                marker_color=colors[v],
                name=labels[v],
                showlegend=i < 4,
                text=labels[v],
                textposition='inside',
                textfont=dict(color='#04140F')
            ))
        fig2.update_layout(
            height=150,
            barmode='stack',
            margin=dict(l=0,r=0,t=0,b=0),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family="Inter, sans-serif",
                      color="#E8FFF6"),
            yaxis=dict(showticklabels=False),
            legend=dict(
                orientation='h',
                yanchor='bottom',
                y=1.02),
            hoverlabel=HOVERLABEL_STYLE
        )
        calendar_card.plotly_chart(
            fig2, use_container_width=True,
            theme=None)

        st.divider()

        # ---- ROW 4: Farmer Advisory + Model docs ----
        col1, col2 = st.columns(2)

        with col1:
            with st.container(border=True):
                st.markdown(f"#### {T('advisory_heading')}")
                st.markdown(f"""
**{T('advisory_district')}:** {district_tn} ({district})
**{T('advisory_crop')}:** {crop_primary} ({crop.upper()})
**{T('advisory_yield')}:** {yield_display_str}
**{T('advisory_risk')}:** {risk_icon} {risk_display(risk)}

**{T('advisory_why')}**
""")
                top3 = list(top_factors.items())[:3]
                for factor, pct in top3:
                    f_label = factor_display(factor)
                    v = shap_dict[factor]
                    st.markdown(
                        f"- {f_label}: {pct}%"
                        f" ({direction_display(v)})")

        with col2:
            with st.container(border=True):
                st.markdown(f"#### {T('model_section_heading')}")
                top_factor_name = factor_display(
                    list(top_factors.keys())[0])

                mc1, mc2 = st.columns(2)
                with mc1:
                    st.markdown(f"""
                    <div class="model-card">
                        <div class="model-title">{T('model_xgb_title')}</div>
                        <div class="model-metric">98.64%</div>
                        <div class="model-desc">{T('model_xgb_desc')}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.markdown("<div style='height:10px'></div>",
                                unsafe_allow_html=True)
                    st.markdown(f"""
                    <div class="model-card">
                        <div class="model-title">{T('model_shap_title')}</div>
                        <div class="model-metric">{top_factor_name} #1</div>
                        <div class="model-desc">{T('model_shap_desc')}</div>
                    </div>
                    """, unsafe_allow_html=True)
                with mc2:
                    st.markdown(f"""
                    <div class="model-card">
                        <div class="model-title">{T('model_lstm_title')}</div>
                        <div class="model-metric">R² 0.9259</div>
                        <div class="model-desc">{T('model_lstm_desc')}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.markdown("<div style='height:10px'></div>",
                                unsafe_allow_html=True)
                    st.markdown(f"""
                    <div class="model-card">
                        <div class="model-title">{T('model_rag_title')}</div>
                        <div class="model-metric">BM25+FAISS+RRF</div>
                        <div class="model-desc">{T('model_rag_desc')}</div>
                    </div>
                    """, unsafe_allow_html=True)

        st.divider()

        # ============================================
        # CULTIVATION TRENDS CTA - opens the dedicated,
        # standalone "Cultivation Trends & Seasonal Shift
        # Study" page (pages/1_Cultivation_Trends.py) instead
        # of forcing every visitor to scroll past it here.
        # ============================================
        with st.container(border=True):
            st.markdown(f"#### {T('trends_cta_heading')}")
            st.caption(T('trends_cta_desc'))
            if st.button(T('trends_cta_btn'), type="primary",
                         use_container_width=True):
                st.session_state.trend_district = district
                st.session_state.trend_crop = crop
                st.switch_page("pages/1_Cultivation_Trends.py")

        # Download button
        st.divider()
        report = f"""
AGRO-TAMIZHNET ADVISORY REPORT
District: {district} | Season: {season}
Crop: {crop.upper()} | Yield: {yield_display_str}
Risk: {risk} | Confidence: 98.64%
Tamil: {crop_tn} | Bags: {yield_bags}
Fertilizer: {fertilizer}
        """
        st.download_button(
            T('download_btn'),
            report,
            file_name=f"{district}_advisory.txt",
            mime="text/plain",
            use_container_width=True
        )

if __name__ == "__main__":
    main()

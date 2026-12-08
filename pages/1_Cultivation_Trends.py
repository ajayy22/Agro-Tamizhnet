# ============================================
# AGRO-TAMIZHNET - CULTIVATION TRENDS & SEASONAL SHIFT STUDY
# A dedicated, standalone page (reached via a button on the main
# results screen) so the timeline/history study doesn't force every
# visitor to scroll past it - it's opt-in, and gets its own full page
# to be visualized on, per guide feedback that the project should
# demonstrate a comparative "then vs now" study of how Tamil Nadu's
# sowing seasons have shifted over time.
# ============================================

import folium
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

from common import (
    CSS, HOVERLABEL_STYLE, CROP_TO_DATASET, crop_tamil, district_coords,
    district_tamil, compute_season_shift, history_district_name,
    load_district_geojson, load_history_data, load_statewide_season_data,
    compute_all_signature_crops, compute_signature_crop_trend,
    crop_display_extended, get_gi_products, DISTRICT_GI_PRODUCTS,
)

st.set_page_config(
    page_title="AGRO-TAMIZHNET - Cultivation Trends",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)
st.markdown(CSS, unsafe_allow_html=True)

# ============================================
# TEXT (Tamil / English) - specific to this page
# ============================================
TEXT2 = {
    'ta': {
        'page_title': '📊 சாகுபடி போக்கு & பருவ மாற்ற ஆய்வு',
        'back_btn': '← பரிந்துரைக்குத் திரும்பு',
        'pick_district_label': 'மாவட்டத்தைத் தேர்ந்தெடுக்கவும்',
        'no_context_info': 'பரிந்துரை பக்கத்திலிருந்து வரவில்லை என்பதால், கீழே ஒரு மாவட்டத்தைத் தேர்வு செய்யவும்.',
        'headline_title': 'இந்த மாவட்டத்தில் {crop} பயிரின் வரலாறு',
        'avg_area': 'சராசரி பரப்பளவு / ஆண்டு',
        'avg_prod': 'சராசரி உற்பத்தி / ஆண்டு',
        'years_tracked': 'பதிவு செய்யப்பட்ட ஆண்டுகள்',
        'verdict_found': 'இந்த மாவட்டத்தில் {crop} ஏற்கனவே {n} ஆண்டுகளாக (1997–2013) பயிரிடப்பட்டு வருகிறது — AI பரிந்துரை உண்மையான வரலாற்று தரவுடன் ஒத்துப்போகிறது.',
        'verdict_missing': 'இந்த மாவட்டத்தில் {crop} பயிரிடப்பட்டதற்கான பதிவு எதுவும் மாநில புள்ளிவிவரத் தரவில் இல்லை — இது ஒரு புதிய பரிந்துரையாக இருக்கலாம், களத்தில் சரிபார்க்கவும்.',
        'no_dataset': '{crop} பயிருக்கான மாவட்ட அளவிலான வரலாற்று தரவு இந்த ஆய்வுத் தொகுப்பில் இல்லை.',
        'area_chart_title': 'ஆண்டு வாரியான பரப்பளவு (ஹெக்டேர்)',
        'top_crops_heading': 'இந்த மாவட்டத்தில் அதிகம் பயிரிடப்பட்ட பயிர்கள்',
        'top_crops_caption': 'ஒவ்வொரு பட்டையும் பதிவில் உள்ள அனைத்து ஆண்டுகளின் (சுமார் 1997–2017) மொத்த கூட்டுத் தொகையைக் காட்டுகிறது — ஒரு ஆண்டின் பரப்பளவு அல்ல.',
        'top_crops_xaxis': 'மொத்த பரப்பளவு, ஹெக்டேர் (அனைத்து ஆண்டுகளும் கூட்டப்பட்டது)',
        'total_area_heading': 'மொத்த பயிர் பரப்பளவு போக்கு',
        'district_map_heading': 'தேர்ந்தெடுக்கப்பட்ட மாவட்டம்',
        'no_area_data': 'இந்த மாவட்டத்திற்கான பரப்பளவு தரவு இல்லை.',
        'shift_heading': 'பருவ மாற்ற ஆய்வு: அப்போதும் இப்போதும் (1998–2017)',
        'shift_intro': 'இந்த மாவட்டத்தில் நெல் பயிரிடப்படும் பருவங்களின் பங்கு ஆண்டுதோறும் எப்படி மாறியுள்ளது என்பதைக் காட்டுகிறது — பாரம்பரிய நிலையான காலண்டர் இன்னும் பொருந்துகிறதா என்பதை நேரடியாகச் சரிபார்க்க.',
        'shift_no_data': 'இந்த மாவட்டத்தில் நெல் பருவத் தரவு போதுமான அளவு பதிவு செய்யப்படவில்லை.',
        'shift_yaxis': 'நெல் பரப்பளவில் % பங்கு',
        'season_autumn': 'குறுவை (Autumn)',
        'season_winter': 'சம்பா (Winter)',
        'season_summer': 'நவரை (Summer)',
        'direction_up': 'உயர்ந்துள்ளது',
        'direction_down': 'குறைந்துள்ளது',
        'verdict_template': '📊 {district}-இல், {season} பருவத்தின் பங்கு 1998 முதல் {pts} புள்ளிகள் {direction} — பாரம்பரிய பருவ கணக்கீடு இங்கு அளவிடக்கூடிய அளவில் மாறி வருகிறது.',
        'verdict_stable': '📊 {district}-இல் நெல் பருவப் பங்கீடு கடந்த 20 ஆண்டுகளில் ஒப்பீட்டளவில் நிலையாக உள்ளது.',
        'metric_recent': '2013–17 சராசரி',
        'statewide_heading': 'மாநில அளவிலான உறுதிப்படுத்தல் (2010–11 முதல் 2019–20 வரை)',
        'statewide_intro': 'இது தமிழ்நாடு அரசின் Season and Crop Report-இல் இருந்து எடுக்கப்பட்ட, முழு மாநிலத்திற்குமான, சரியான எண்களைக் கொண்ட தரவு — மாவட்ட அளவிலான % கணக்கீட்டை உறுதிப்படுத்த இது பயன்படுகிறது.',
        'statewide_yaxis': '% பங்கு (மாநிலம் முழுவதும்)',
        'signature_heading': 'மாவட்ட சிறப்புப் பயிர்கள் — அப்போதும் இப்போதும்',
        'signature_intro': 'ஒவ்வொரு மாவட்டமும் ஒரு குறிப்பிட்ட பயிருக்குப் பெயர் பெற்றுள்ளது. இது "specialization index" எனும் முறையில் கணக்கிடப்படுகிறது — இந்த மாவட்டம் அந்தப் பயிரின் பரப்பளவில் மாநில சராசரியை விட எத்தனை மடங்கு அதிக பங்களிப்பு செய்கிறது என்பதை அளவிடுகிறது. வெறும் "மிக அதிக பரப்பளவு கொண்ட பயிர்" எனப் பார்த்தால் எல்லா மாவட்டங்களிலும் நெல் வந்துவிடும் (ஏனெனில் நெல் எல்லா இடத்திலும் பயிரிடப்படுகிறது) — இந்த முறை உண்மையான தனித்துவமான பயிரைக் கண்டறிகிறது.',
        'signature_map_heading': 'எந்த மாவட்டம் எந்தப் பயிருக்குப் பெயர் பெற்றது?',
        'signature_map_alias': 'சிறப்புப் பயிர்',
        'signature_this_heading': '{district}-இன் சிறப்புப் பயிர்: {crop}',
        'signature_map_caption': 'இந்த வண்ணங்கள் ஒவ்வொரு மாவட்டத்திலும் மிக அதிக பரப்பளவில் பயிரிடப்படும் பயிரைக் குறிக்கின்றன (இந்த மாவட்டம் அறியப்படும் பயிர்).',
        'signature_specialty_note': '📌 இது தவிர, இந்த மாவட்டம் {crop} பயிரையும் மற்ற மாவட்டங்களை விட விகிதாசாரமாக அதிகமாக பயிரிடுகிறது (மாநில சராசரியை விட {lq}× செறிவு).',
        'gi_heading': '🏅 அதிகாரப்பூர்வமாக அங்கீகரிக்கப்பட்ட சிறப்பு (GI அடையாளம்)',
        'gi_intro': 'இது மேலே உள்ள இரண்டிலிருந்தும் வேறுபட்டது — இது பரப்பளவு புள்ளிவிவரம் அல்ல, மாறாக இந்திய அரசின் Geographical Indication பதிவகம் இந்த மாவட்டத்தின் ஒரு குறிப்பிட்ட விவசாய விளைபொருளை அதிகாரப்பூர்வமாக அங்கீகரித்துள்ளதைக் குறிக்கிறது.',
        'gi_found': 'இந்த மாவட்டத்திற்கு பதிவு செய்யப்பட்ட GI விவசாய விளைபொருள்(கள்):',
        'gi_none': 'இந்த மாவட்டத்திற்கு பதிவு செய்யப்பட்ட விவசாய GI அடையாளம் எதுவும் இல்லை (தமிழ்நாட்டின் 31 மாவட்டங்களில் 9 மாவட்டங்களுக்கு மட்டுமே தற்போது உள்ளது).',
        'gi_statewide_heading': 'தமிழ்நாட்டில் GI-அடையாளம் பெற்ற விவசாய விளைபொருட்கள் (மாநில அளவில்)',
        'gi_source': 'ஆதாரம்: Geographical Indications Registry of India (DPIIT), NABARD-MABIF தொகுப்பு வழியாக.',
        'signature_trend_insufficient': 'இது இந்த மாவட்டத்தின் தெளிவான சிறப்புப் பயிர் என்றாலும் (மேலே உள்ள அளவீட்டைப் பார்க்கவும்), ஒரு முழுமையான "அப்போதும் இப்போதும்" போக்கு வரைபடத்தை உருவாக்க போதுமான தொடர்ச்சியான ஆண்டு தரவு இந்த தொகுப்பில் இல்லை.',
        'signature_no_crop': 'இந்த மாவட்டத்திற்கு இந்த தரவுத்தொகுப்பில் இருந்து ஒரு தனித்துவமான சிறப்புப் பயிரைக் கண்டறிய முடியவில்லை.',
        'signature_area_yaxis': 'சாகுபடி பரப்பளவு (ஹெக்டேர்)',
        'signature_metric_early': 'ஆரம்ப ஆண்டுகள் சராசரி',
        'signature_metric_recent': 'சமீபத்திய ஆண்டுகள் சராசரி',
        'signature_verdict_grown': '📈 {district}-இல் {crop} சாகுபடி பரப்பளவு ஆரம்ப ஆண்டுகளை விட {pct}% அதிகரித்துள்ளது.',
        'signature_verdict_shrunk': '📉 {district}-இல் {crop} சாகுபடி பரப்பளவு ஆரம்ப ஆண்டுகளை விட {pct}% குறைந்துள்ளது.',
        'signature_verdict_stable': '➡️ {district}-இல் {crop} சாகுபடி பரப்பளவு ஆரம்ப ஆண்டுகளுடன் ஒப்பிடும்போது ஒப்பீட்டளவில் நிலையாக உள்ளது.',
        'methodology_heading': 'தரவு பற்றிய நேர்மையான குறிப்பு',
        'methodology_desc': 'இந்த அளவு பகுப்பாய்வு நெல் பயிரின் மீது மட்டும் காட்டப்படுகிறது — ஏனெனில் அரசு தரவுத்தொகுப்பில் இதுவே பருவப் பிரிவு துல்லியமாகப் பதிவு செய்யப்பட்ட ஒரே பயிர். மற்ற முக்கிய பயிர்கள் (நிலக்கடலை, பருத்தி, மக்காச்சோளம், கரும்பு) "முழு ஆண்டு" எனப் பதிவாகியுள்ளதால், அவற்றுக்கு இதே மாவட்ட அளவிலான பகுப்பாய்வு செய்ய முடியவில்லை. நிலையான மாநில/தேசிய காலநிலை ஆய்வுகள் இதே போக்கை (மழையின் மாறுபாடு அதிகரிப்பு) பிற பயிர்களுக்கும் பொதுமைப்படுத்த ஆதரவு அளிக்கின்றன.',
    },
    'en': {
        'page_title': '📊 Cultivation Trends & Seasonal Shift Study',
        'back_btn': '← Back to recommendation',
        'pick_district_label': 'Select a district',
        'no_context_info': "You didn't arrive from the recommendation page, so pick a district below.",
        'headline_title': 'History of {crop} in this district',
        'avg_area': 'Avg area / year',
        'avg_prod': 'Avg production / year',
        'years_tracked': 'Years on record',
        'verdict_found': '{crop} has been grown in this district for {n} of the years on record (1997–2013) — the AI recommendation lines up with real historical data.',
        'verdict_missing': 'No record of {crop} being grown in this district in the state statistics — this may be a novel recommendation worth verifying in the field.',
        'no_dataset': 'District-level historical data for {crop} is not tracked in this dataset.',
        'area_chart_title': 'Area by year (hectares)',
        'top_crops_heading': 'Most-grown crops in this district',
        'top_crops_caption': 'Each bar is the total added up across every year on record (~1997–2017) — not a single year\'s area.',
        'top_crops_xaxis': 'Total area, hectares (summed across all years)',
        'total_area_heading': 'Total cultivated area trend',
        'district_map_heading': 'Selected district',
        'no_area_data': 'No cultivated-area data available for this district.',
        'shift_heading': 'Seasonal Shift Study: Then vs. Now (1998–2017)',
        'shift_intro': "Shows how the share of this district's rice area sown in each traditional season has changed year by year — a direct, data-based check on whether the fixed calendar farmers rely on still holds.",
        'shift_no_data': 'Not enough rice season-wise data is recorded for this district.',
        'shift_yaxis': '% share of rice area',
        'season_autumn': 'Kuruvai (Autumn)',
        'season_winter': 'Samba (Winter)',
        'season_summer': 'Navarai (Summer)',
        'direction_up': 'risen',
        'direction_down': 'fallen',
        'verdict_template': "📊 In {district}, the {season} season's share has {direction} by {pts} points since 1998 — the traditional fixed calendar is measurably shifting here.",
        'verdict_stable': '📊 In {district}, the rice season mix has stayed relatively stable over the past 20 years.',
        'metric_recent': '2013–17 avg',
        'statewide_heading': 'Statewide corroboration (2010-11 to 2019-20)',
        'statewide_intro': "Exact-number, whole-of-Tamil-Nadu data from the government's Season and Crop Report, used here to cross-check the district-level % trend above with an independent, more recent source.",
        'statewide_yaxis': '% share (statewide)',
        'signature_heading': 'District Signature Crops — Then vs. Now',
        'signature_intro': "Every district turns out to be disproportionately known for one crop. This is computed as a specialization index (location quotient): how many times more of a crop's area this district holds compared to its share of Tamil Nadu overall. Simply picking the crop with the largest area would return Rice almost everywhere, since rice is grown nearly everywhere - this method instead surfaces each district's genuine specialty.",
        'signature_map_heading': 'Which crop is each district known for?',
        'signature_map_alias': 'Signature crop',
        'signature_this_heading': "{district}'s signature crop: {crop}",
        'signature_map_caption': "Colors show each district's single largest crop by area (the crop this district is actually known for).",
        'signature_specialty_note': "📌 This district also grows disproportionately more {crop} than other districts do ({lq}× the state average concentration).",
        'gi_heading': '🏅 Officially recognized specialty (GI tag)',
        'gi_intro': "This is a different kind of fact from the two above - not an area statistic, but formal recognition from the Government of India's Geographical Indication registry that this district produces a specific, named agricultural specialty.",
        'gi_found': 'Registered agricultural GI product(s) for this district:',
        'gi_none': 'No registered agricultural GI tag for this district (only 9 of 31 Tamil Nadu districts currently have one).',
        'gi_statewide_heading': "Tamil Nadu's GI-tagged agricultural products (statewide)",
        'gi_source': 'Source: Geographical Indications Registry of India (DPIIT), compiled via NABARD-MABIF.',
        'signature_trend_insufficient': "This is clearly this district's specialty crop (see the index above), but there isn't enough consecutive-year data in this dataset to chart a full then-vs-now trend for it.",
        'signature_no_crop': 'No distinctive specialty crop could be identified for this district from this dataset.',
        'signature_area_yaxis': 'Cultivated area (hectares)',
        'signature_metric_early': 'Earliest years avg',
        'signature_metric_recent': 'Most recent years avg',
        'signature_verdict_grown': "📈 {crop} cultivation in {district} has grown {pct}% compared to the earliest years on record.",
        'signature_verdict_shrunk': "📉 {crop} cultivation in {district} has shrunk {pct}% compared to the earliest years on record.",
        'signature_verdict_stable': "➡️ {crop} cultivation in {district} has stayed relatively stable compared to the earliest years on record.",
        'methodology_heading': 'Honest note on the data',
        'methodology_desc': "This quantitative trend is shown for rice only, because it's the one crop the government dataset records with a genuine seasonal split. Other major Tamil Nadu crops (groundnut, cotton, maize, sugarcane) are recorded only as \"Whole Year\" entries, so the same district-level analysis can't be repeated for them from this dataset. Established state/national climate research supports generalizing the same underlying pattern (rising rainfall variability) to other crops as well.",
    },
}


def T2(key):
    lang = st.session_state.get('lang', 'ta')
    return TEXT2[lang][key]


if 'lang' not in st.session_state:
    st.session_state.lang = 'ta'
lang = st.session_state.lang

# ---- Header / navigation ----
top_l, _, top_ta, top_en = st.columns([2, 3, 1, 1])
with top_l:
    if st.button(T2('back_btn')):
        st.switch_page("app.py")
with top_ta:
    if st.button("தமிழ்", use_container_width=True,
                 disabled=(lang == 'ta'), key="trends_lang_ta"):
        st.session_state.lang = 'ta'
        st.rerun()
with top_en:
    if st.button("English", use_container_width=True,
                 disabled=(lang == 'en'), key="trends_lang_en"):
        st.session_state.lang = 'en'
        st.rerun()

st.markdown(f"## {T2('page_title')}")

district = st.session_state.get('trend_district')
crop = st.session_state.get('trend_crop')

if not district:
    st.info(T2('no_context_info'))
    options = sorted(district_coords.keys())
    district = st.selectbox(
        T2('pick_district_label'),
        options,
        format_func=lambda d: (
            district_tamil.get(d, d) if lang == 'ta' else d.title()))

district_tn = district_tamil.get(district, district) if lang == 'ta' \
    else district.title()
crop_primary = None
if crop:
    crop_primary = (crop_tamil.get(crop, crop) if lang == 'ta'
                    else crop.title())

st.markdown(f"### {district_tn} ({district})")

yield_hist, area_hist = load_history_data()
geo = load_district_geojson()
hist_district = history_district_name(district)

# ============================================
# HEADLINE: recommended crop vs real district history
# (only shown when we arrived with a recommended crop in context)
# ============================================
if crop:
    dataset_crop = CROP_TO_DATASET.get(crop.lower())
    with st.container(border=True):
        st.markdown(f"""
        <div style="font-family:'Orbitron',sans-serif; font-size:17px;
                    color:#4CFFC4; text-shadow:0 0 6px rgba(76,255,196,0.3);
                    font-weight:600; margin-bottom:12px;">
            {T2('headline_title').format(crop=crop_primary)}
        </div>
        """, unsafe_allow_html=True)

        if dataset_crop is None:
            st.info(T2('no_dataset').format(crop=crop_primary))
        else:
            crop_area_rows = yield_hist[
                (yield_hist.District_Name == hist_district) &
                (yield_hist.Crop == dataset_crop)]
            crop_prod_rows = crop_area_rows.dropna(subset=['Production'])
            years_found = crop_area_rows['Crop_Year'].nunique()

            if years_found == 0:
                st.warning(T2('verdict_missing').format(crop=crop_primary))
            else:
                avg_area = crop_area_rows['Area'].mean()
                avg_prod = (crop_prod_rows['Production'].mean()
                            if len(crop_prod_rows) else None)

                st.success(T2('verdict_found').format(
                    crop=crop_primary, n=years_found))

                hc1, hc2, hc3 = st.columns(3)
                hc1.metric(T2('avg_area'), f"{avg_area:,.0f} ha")
                hc2.metric(T2('avg_prod'),
                           f"{avg_prod:,.0f} t"
                           if avg_prod is not None else "—")
                hc3.metric(T2('years_tracked'), f"{years_found} / 17")

                trend = crop_area_rows.groupby(
                    'Crop_Year')['Area'].sum().reset_index()
                fig3 = go.Figure(go.Scatter(
                    x=trend['Crop_Year'], y=trend['Area'],
                    mode='lines+markers',
                    line=dict(color='#4CFFC4', width=2),
                    marker=dict(size=6)))
                fig3.update_layout(
                    height=220,
                    margin=dict(l=0, r=0, t=10, b=0),
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(family="Inter, sans-serif", color="#E8FFF6"),
                    yaxis_title=T2('area_chart_title'),
                    showlegend=False,
                    hoverlabel=HOVERLABEL_STYLE)
                st.plotly_chart(fig3, use_container_width=True, theme=None)

    st.divider()

# ============================================
# District map + most-grown crops + total area trend
# ============================================
dist_area = area_hist[area_hist.District == hist_district]

hcol_map, hcol_top = st.columns([1, 1])

with hcol_map:
    with st.container(border=True):
        st.markdown(f"#### {T2('district_map_heading')}")
        dist_features = [
            f for f in geo['features']
            if f['properties'].get('district_key') == district]
        lat, lon = district_coords[district]
        dist_map = folium.Map(
            location=[lat, lon],
            zoom_start=9,
            tiles='CartoDB dark_matter',
            zoom_control=False,
            scrollWheelZoom=False,
            dragging=False)
        folium.GeoJson(
            {'type': 'FeatureCollection', 'features': dist_features},
            style_function=lambda f: {
                'fillColor': '#FF6B5D', 'color': '#FFFFFF',
                'weight': 2, 'fillOpacity': 0.75}
        ).add_to(dist_map)
        st_folium(dist_map, width=340, height=280, returned_objects=[])

with hcol_top:
    with st.container(border=True):
        st.markdown(f"#### {T2('top_crops_heading')}")
        if dist_area.empty:
            st.info(T2('no_area_data'))
        else:
            st.caption(T2('top_crops_caption'))
            top_crops = (
                dist_area.groupby('Crop')['Area'].sum()
                .sort_values(ascending=False).head(6))
            fig4 = go.Figure(go.Bar(
                x=top_crops.values, y=top_crops.index,
                orientation='h', marker_color='#4CFFC4',
                hovertemplate='%{y}: %{x:,.0f} ha total (all years)<extra></extra>'))
            fig4.update_layout(
                height=280,
                margin=dict(l=0, r=0, t=10, b=0),
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(family="Inter, sans-serif", color="#E8FFF6"),
                xaxis_title=T2('top_crops_xaxis'),
                hoverlabel=HOVERLABEL_STYLE)
            st.plotly_chart(fig4, use_container_width=True, theme=None)

if not dist_area.empty:
    with st.container(border=True):
        st.markdown(f"#### {T2('total_area_heading')}")
        area_trend = dist_area.groupby('Year')['Area'].sum().reset_index()
        fig5 = go.Figure(go.Scatter(
            x=area_trend['Year'], y=area_trend['Area'],
            mode='lines', fill='tozeroy',
            line=dict(color='#4CFFC4', width=2)))
        fig5.update_layout(
            height=220,
            margin=dict(l=0, r=0, t=10, b=0),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family="Inter, sans-serif", color="#E8FFF6"),
            hoverlabel=HOVERLABEL_STYLE)
        st.plotly_chart(fig5, use_container_width=True, theme=None)

st.divider()

# ============================================
# SEASONAL SHIFT STUDY (district-level, then vs now)
# ============================================
st.markdown(f"### {T2('shift_heading')}")
st.caption(T2('shift_intro'))

shift_df = compute_season_shift(area_hist, district)
season_label_map = {
    'Autumn': T2('season_autumn'),
    'Winter': T2('season_winter'),
    'Summer': T2('season_summer'),
}
season_colors = {'Autumn': '#FF9B6B', 'Winter': '#4CFFC4', 'Summer': '#FFD86B'}

if shift_df is None or shift_df.empty:
    st.info(T2('shift_no_data'))
else:
    n_early = min(5, len(shift_df))
    first_avg = shift_df.iloc[:n_early][['Autumn', 'Winter', 'Summer']].mean()
    last_avg = shift_df.iloc[-n_early:][['Autumn', 'Winter', 'Summer']].mean()
    change = last_avg - first_avg

    with st.container(border=True):
        sc1, sc2, sc3 = st.columns(3)
        for col, s in zip([sc1, sc2, sc3], ['Autumn', 'Winter', 'Summer']):
            col.metric(season_label_map[s], f"{last_avg[s]:.1f}%",
                       f"{change[s]:+.1f} pts")
        st.caption(T2('metric_recent'))

        fig6 = go.Figure()
        for s in ['Autumn', 'Winter', 'Summer']:
            fig6.add_trace(go.Scatter(
                x=shift_df['Year'], y=shift_df[s],
                mode='lines+markers', name=season_label_map[s],
                line=dict(width=2.4, color=season_colors[s]),
                marker=dict(size=5)))
        fig6.update_layout(
            height=320,
            margin=dict(l=0, r=0, t=10, b=0),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family="Inter, sans-serif", color="#E8FFF6"),
            yaxis_title=T2('shift_yaxis'),
            legend=dict(orientation='h', yanchor='bottom', y=1.02),
            hovermode='x unified',
            hoverlabel=HOVERLABEL_STYLE)
        st.plotly_chart(fig6, use_container_width=True, theme=None)

        biggest_season = change.abs().idxmax()
        pts = change[biggest_season]
        if abs(pts) < 3:
            st.info(T2('verdict_stable').format(district=district_tn))
        else:
            direction_key = 'direction_up' if pts > 0 else 'direction_down'
            st.warning(T2('verdict_template').format(
                district=district_tn,
                season=season_label_map[biggest_season],
                direction=T2(direction_key),
                pts=abs(round(pts, 1))))

st.divider()

# ============================================
# STATEWIDE CORROBORATION (2010-11 to 2019-20, exact numbers)
# ============================================
st.markdown(f"### {T2('statewide_heading')}")
st.caption(T2('statewide_intro'))

state_df = load_statewide_season_data()
with st.container(border=True):
    fig7 = go.Figure()
    for col, label_key, color in [
            ('Kuruvai_pct', 'season_autumn', '#FF9B6B'),
            ('Samba_pct', 'season_winter', '#4CFFC4'),
            ('Navarai_pct', 'season_summer', '#FFD86B')]:
        fig7.add_trace(go.Scatter(
            x=state_df['Year'], y=state_df[col],
            mode='lines+markers', name=T2(label_key),
            line=dict(width=2.4, color=color), marker=dict(size=5)))
    fig7.update_layout(
        height=300,
        margin=dict(l=0, r=0, t=10, b=0),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Inter, sans-serif", color="#E8FFF6"),
        yaxis_title=T2('statewide_yaxis'),
        legend=dict(orientation='h', yanchor='bottom', y=1.02),
        hovermode='x unified',
        hoverlabel=HOVERLABEL_STYLE)
    st.plotly_chart(fig7, use_container_width=True, theme=None)

st.divider()

# ============================================
# DISTRICT SIGNATURE CROPS - THEN VS NOW
# (what the guide asked for: every district has a crop it's famous
# for - label that, then compare its cultivation now vs historically)
# ============================================
st.markdown(f"### {T2('signature_heading')}")
st.caption(T2('signature_intro'))

signature_map = compute_all_signature_crops(area_hist)

with st.container(border=True):
    st.markdown(f"#### {T2('signature_map_heading')}")

    label_field = 'district_label_ta' if lang == 'ta' else 'district_label_en'
    sig_geo = {'type': 'FeatureCollection', 'features': []}
    for feat in geo['features']:
        key = feat['properties'].get('district_key')
        info = signature_map.get(key)
        new_feat = dict(feat)
        new_feat['properties'] = dict(feat['properties'])
        new_feat['properties']['dominant_crop_label'] = (
            crop_display_extended(info['dominant_crop'], lang)
            if info else '-')
        sig_geo['features'].append(new_feat)

    palette = ['#4CFFC4', '#FF6B5D', '#FFD86B', '#7FB2FF', '#C792EA',
               '#66D9A6', '#F4A261', '#E76F51', '#8ECAE6', '#FFB4A2',
               '#B5E48C', '#9D8DF1', '#F6BD60', '#84A98C', '#F28482']
    unique_crops = sorted({v['dominant_crop'] for v in signature_map.values()})
    color_of = {c: palette[i % len(palette)]
                for i, c in enumerate(unique_crops)}

    def sig_style_fn(feature):
        key = feature['properties'].get('district_key')
        info = signature_map.get(key)
        if not info:
            return {'fillColor': '#2A2E33', 'color': '#555555',
                    'weight': 1, 'fillOpacity': 0.4}
        return {'fillColor': color_of[info['dominant_crop']],
                'color': '#FFFFFF', 'weight': 1, 'fillOpacity': 0.78}

    sig_map = folium.Map(
        location=[10.8, 78.6], zoom_start=7,
        tiles='CartoDB dark_matter',
        zoom_control=False, scrollWheelZoom=False)
    folium.GeoJson(
        sig_geo,
        style_function=sig_style_fn,
        highlight_function=lambda f: {'fillOpacity': 0.95, 'weight': 2},
        tooltip=folium.GeoJsonTooltip(
            fields=[label_field, 'dominant_crop_label'],
            aliases=[T2('district_map_heading') + ':',
                     T2('signature_map_alias') + ':'],
            sticky=True),
    ).add_to(sig_map)
    st_folium(sig_map, width=900, height=480, returned_objects=[])
    st.caption(T2('signature_map_caption'))

# ---- Statewide GI-tag summary (a third, independent "known for" fact) ----
with st.container(border=True):
    st.markdown(f"#### {T2('gi_statewide_heading')}")
    st.caption(T2('gi_intro'))
    gi_rows = []
    for gi_district in sorted(DISTRICT_GI_PRODUCTS.keys()):
        label = (district_tamil.get(gi_district, gi_district) if lang == 'ta'
                  else gi_district.title())
        products = ", ".join(DISTRICT_GI_PRODUCTS[gi_district])
        gi_rows.append(f"**{label}** — {products}")
    st.markdown("  \n".join(f"🏅 {row}" for row in gi_rows))
    st.caption(T2('gi_source'))

# ---- Then vs now, for the currently selected district's dominant crop ----
with st.container(border=True):
    sig_info = signature_map.get(district)
    if not sig_info:
        st.info(T2('signature_no_crop'))
    else:
        sig_crop = sig_info['dominant_crop']
        sig_crop_tn = crop_display_extended(sig_crop, lang)
        st.markdown(f"#### {T2('signature_this_heading').format(district=district_tn, crop=sig_crop_tn)}")

        specialty_crop = sig_info.get('specialty_crop')
        if specialty_crop and specialty_crop != sig_crop:
            specialty_tn = crop_display_extended(specialty_crop, lang)
            st.caption(T2('signature_specialty_note').format(
                crop=specialty_tn, lq=sig_info['specialty_lq']))

        gi_products = get_gi_products(district)
        st.markdown(f"**{T2('gi_heading')}**")
        if gi_products:
            st.success(T2('gi_found') + " " + ", ".join(gi_products))
        else:
            st.info(T2('gi_none'))

        sig_trend = compute_signature_crop_trend(area_hist, district, sig_crop)
        if sig_trend is None:
            st.info(T2('signature_trend_insufficient'))
        else:
            n_early = min(5, len(sig_trend))
            early_avg = sig_trend.iloc[:n_early]['Area'].mean()
            recent_avg = sig_trend.iloc[-n_early:]['Area'].mean()
            pct_change = ((recent_avg - early_avg) / early_avg * 100
                          if early_avg else 0)

            sc1, sc2 = st.columns(2)
            sc1.metric(T2('signature_metric_early'), f"{early_avg:,.0f} ha")
            sc2.metric(T2('signature_metric_recent'),
                       f"{recent_avg:,.0f} ha", f"{pct_change:+.1f}%")

            fig8 = go.Figure(go.Scatter(
                x=sig_trend['Year'], y=sig_trend['Area'],
                mode='lines+markers', fill='tozeroy',
                line=dict(color='#4CFFC4', width=2.4),
                marker=dict(size=5)))
            fig8.update_layout(
                height=280,
                margin=dict(l=0, r=0, t=10, b=0),
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(family="Inter, sans-serif", color="#E8FFF6"),
                yaxis_title=T2('signature_area_yaxis'),
                hoverlabel=HOVERLABEL_STYLE)
            st.plotly_chart(fig8, use_container_width=True, theme=None)

            if abs(pct_change) < 5:
                st.info(T2('signature_verdict_stable').format(
                    crop=sig_crop_tn, district=district_tn))
            elif pct_change > 0:
                st.success(T2('signature_verdict_grown').format(
                    crop=sig_crop_tn, district=district_tn,
                    pct=round(pct_change, 1)))
            else:
                st.warning(T2('signature_verdict_shrunk').format(
                    crop=sig_crop_tn, district=district_tn,
                    pct=round(abs(pct_change), 1)))

st.divider()

with st.container(border=True):
    st.markdown(f"#### {T2('methodology_heading')}")
    st.caption(T2('methodology_desc'))

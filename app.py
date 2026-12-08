"""CS 230 | NYC Pickup Explorer.
Name: Advay Kajaria | Section: [enter section]
Dataset: Instructor-provided Uber NYC pickups, April 2014 sample.
App URL: [not deployed]
Description: Explore historical pickup activity by hour, base and location.
LLM: ChatGPT (GPT-6.2). References: instructor-supplied CSV;
https://docs.streamlit.io/ ; https://plotly.com/python/ ; https://python-visualization.github.io/folium/
Student must approve, understand and label their own skill work before submission.
"""
from pathlib import Path
import pandas as pd
import plotly.express as px
import folium
from folium.plugins import HeatMap

DATA = Path(__file__).parent / 'uber_nyc_pickups_april2014_sample.csv'

# Candidate #[DICT_DRIVEN] (AUGMENT): dictionary controls the hour windows and their labels.
WINDOWS = {
    'Night (10 PM–5:59 AM)': (22, 5),
    'Morning (6 AM–11:59 AM)': (6, 11),
    'Afternoon (12 PM–5:59 PM)': (12, 17),
    'Evening (6 PM–9:59 PM)': (18, 21),
    'All hours': (0, 23),
}


def load_data(path=DATA):
    """Parse time and coordinates; discard unusable rows, preserve pickup records."""
    data = pd.read_csv(path)
    data['Date/Time'] = pd.to_datetime(data['Date/Time'], format='%m/%d/%Y %H:%M:%S', errors='coerce')
    # Candidate #[STR_CLEAN] (IDENTIFY & EXPLAIN): normalize the base code before grouping.
    data['Base'] = data['Base'].astype('string').str.strip().str.upper()
    data['Base'] = data['Base'].replace('', pd.NA)
    for column in ['Lat', 'Lon']:
        data[column] = pd.to_numeric(data[column], errors='coerce')
    data = data.dropna(subset=['Date/Time', 'Base', 'Lat', 'Lon']).copy()
    data = data[data['Lat'].between(-90, 90) & data['Lon'].between(-180, 180)].copy()
    data['Hour'] = data['Date/Time'].dt.hour
    return data


def select_pickups(data, bases, start, end, dates):
    """Use inclusive hours and dates, including windows crossing midnight."""
    # Candidate #[AI_REWRITE] (REVISE / REWRITE): compare with a simple between() filter, which fails at midnight.
    if start <= end:
        hours = data['Hour'].between(start, end)
    else:
        hours = (data['Hour'] >= start) | (data['Hour'] <= end)
    days = data['Date/Time'].dt.date
    return data.loc[hours & data['Base'].isin(bases) & days.between(*dates)].copy()


def hourly_counts(data):
    """Count all 24 hours, retaining zero-count hours."""
    # Candidate REUSE_FUNC: called by chart and verification tests.
    return (data.groupby('Hour').size().reindex(range(24), fill_value=0)
            .rename('Pickups').reset_index())


def base_counts(data):
    """Count and sort pickups by dispatch base."""
    # Candidate #[LOOP_VS_PANDAS] (IDENTIFY & EXPLAIN): compare the loop's tally with pandas groupby.
    counts = {}
    for base in data['Base']:
        counts[base] = counts.get(base, 0) + 1
    grouped = data.groupby('Base').size().to_dict()
    if counts != grouped:
        raise ValueError('Counting methods disagree')
    result = pd.DataFrame(list(counts.items()), columns=['Base', 'Pickups'])
    return result.sort_values(['Pickups', 'Base'], ascending=[False, True])


def selection_message(bases, dates, selected):
    # Candidate #[INPUT_CHECK] (AUGMENT): distinguish missing input from a zero-row result.
    if not bases:
        return 'Select at least one dispatch base.'
    if not isinstance(dates, (tuple, list)) or len(dates) != 2:
        return 'Choose both a start and an end date.'
    if dates[0] > dates[1]:
        return 'Choose a start date before the end date.'
    if selected is not None and selected.empty:
        return 'No pickups match these filters. Try another time or date range.'
    return None


def make_charts(selected):
    bar = px.bar(base_counts(selected), x='Base', y='Pickups', color='Base',
                 title='Recorded pickups by dispatch base', labels={'Base': 'Dispatch base', 'Pickups': 'Pickup count'},
                 color_discrete_sequence=px.colors.qualitative.Safe)
    bar.update_layout(legend_title_text='Dispatch base', xaxis={'categoryorder': 'total descending'})
    line = px.line(hourly_counts(selected), x='Hour', y='Pickups', markers=True,
                   title='Recorded pickups by hour of day', labels={'Hour': 'Hour (24-hour clock)', 'Pickups': 'Pickup count'})
    line.update_traces(line_color='#2166ac', name='Recorded pickups', showlegend=True)
    line.update_xaxes(dtick=2, range=[0, 23])
    line.update_yaxes(rangemode='tozero')
    return bar, line


def make_map(selected):
    """Create a heat map from the selected pickup coordinates."""
    centre = [selected['Lat'].median(), selected['Lon'].median()]
    pickup_map = folium.Map(location=centre, zoom_start=11, tiles='OpenStreetMap')
    HeatMap(selected[['Lat', 'Lon']].values.tolist(), name='Pickup density', radius=16,
            blur=12, gradient={0.2: '#2166ac', 0.5: '#67a9cf', 0.8: '#fdae61', 1.0: '#b2182b'}).add_to(pickup_map)
    folium.LayerControl().add_to(pickup_map)
    return pickup_map


def main():
    import streamlit as st
    import streamlit.components.v1 as components
    st.set_page_config(page_title='NYC Pickup Explorer', layout='wide')
    st.title('NYC Pickup Explorer | April 2014')
    st.write('For a transport planning student exploring where and when recorded Uber pickups occurred.')
    data = load_data()
    bases = st.sidebar.multiselect('Dispatch bases', sorted(data['Base'].unique()), default=sorted(data['Base'].unique()))
    window = st.sidebar.selectbox('Time window', list(WINDOWS), index=list(WINDOWS).index('All hours'))
    first, last = data['Date/Time'].dt.date.min(), data['Date/Time'].dt.date.max()
    dates = st.sidebar.date_input('Pickup dates', value=(first, last), min_value=first, max_value=last)
    page = st.sidebar.radio('Explore', ['Overview and charts', 'Pickup heat map'])
    message = selection_message(bases, dates, None)
    if message:
        st.warning(message)
        return
    start, end = WINDOWS[window]
    selected = select_pickups(data, bases, start, end, dates)
    message = selection_message(bases, dates, selected)
    if message:
        st.info(message)
        return
    a, b = st.columns(2)
    a.metric('Matching pickups', f'{len(selected):,}')
    b.metric('Share of supplied sample', f'{len(selected)/len(data):.1%}')
    if page == 'Overview and charts':
        bar, line = make_charts(selected)
        st.subheader('1. Which bases account for the most selected pickups?')
        st.plotly_chart(bar, use_container_width=True)
        st.subheader('2. At which hours were selected pickups most frequent?')
        st.plotly_chart(line, use_container_width=True)
        st.caption('Hours outside the selected window appear as zero by design.')
        peak = hourly_counts(selected).sort_values(['Pickups','Hour'], ascending=[False, True]).iloc[0]
        st.write(f'One highest-count hour is {int(peak.Hour):02d}:00 with {int(peak.Pickups)} pickups.')
    else:
        st.subheader('3. Where do selected pickups cluster?')
        st.caption('Blue to red indicates increasing relative density on this map, not noise or traffic levels.')
        components.html(make_map(selected).get_root().render(), height=540)
    # Candidate FILE_IO: reads CSV in load_data; export selected rows via download.
    st.download_button('Download matching pickups (CSV)', selected.to_csv(index=False),
                       file_name='selected_pickups.csv', mime='text/csv')
    st.caption('Source: supplied 3,000-row April 2014 sample. Counts are not citywide totals, current demand, safety, or noise measurements. Base codes are dispatch identifiers, not neighbourhoods. Date filters apply to calendar dates even for overnight windows.')


if __name__ == '__main__':
    main()

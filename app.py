"""CS 230 | NYC Pickup Explorer.
Name: Advay Kajaria
Section: 2
Dataset: Uber NYC Pickups - April 2014
App URL: https://advay-nyc-pickups.streamlit.app

Description:
An interactive application that analyses Uber pickup
activity by dispatch base, time and geographical location.


References:
Instructor-provided Uber NYC dataset
https://docs.streamlit.io/
https://plotly.com/python/
https://python-visualization.github.io/folium/
"""
from pathlib import Path
from datetime import date
import pandas as pd
import plotly.express as px
import folium
from folium.plugins import HeatMap

DATA = Path(__file__).parent / 'uber_nyc_pickups_april2014_sample.csv'

# #[DICT_DRIVEN] AUGMENT
WINDOWS = {
    'Night (10 PM–5:59 AM)': (22, 5),
    'Morning (6 AM–11:59 AM)': (6, 11),
    'Afternoon (12 PM–5:59 PM)': (12, 17),
    'Evening (6 PM–9:59 PM)': (18, 21),
    'All hours': (0, 23),
    'Morning commute (7 AM–9:59 AM)': (7, 9),
    'Evening commute (4 PM–6:59 PM)': (16, 18),
}


def load_data(path=DATA):
    """Parse time and coordinates; discard unusable rows, preserve pickup records."""
    data = pd.read_csv(path)
    data['Date/Time'] = pd.to_datetime(data['Date/Time'], format='%m/%d/%Y %H:%M:%S', errors='coerce')
    # #[STR_CLEAN] IDENTIFY & EXPLAIN
    data['Base'] = data['Base'].astype('string').str.strip().str.upper()
    data['Base'] = data['Base'].replace('', pd.NA)
    for column in ['Lat', 'Lon']:
        data[column] = pd.to_numeric(data[column], errors='coerce')
    data = data.dropna(subset=['Date/Time', 'Base', 'Lat', 'Lon']).copy()
    data = data[data['Lat'].between(-90, 90) & data['Lon'].between(-180, 180)].copy()
    data['Hour'] = data['Date/Time'].dt.hour
    return data


# #[AI_REWRITE] REVISE / REWRITE
def select_pickups(data, bases, start, end, dates):
    """Use inclusive hours and dates, including windows crossing midnight."""
    # Keep each filter separate so the conditions can be inspected independently.
    if start <= end:
        hour_filter = data['Hour'].between(start, end)
    else:
        hour_filter = (data['Hour'] >= start) | (data['Hour'] <= end)
    base_filter = data['Base'].isin(bases)
    pickup_dates = data['Date/Time'].dt.date
    date_filter = pickup_dates.between(dates[0], dates[1])
    matching = hour_filter & base_filter & date_filter
    return data.loc[matching].copy()


# #[REUSE_FUNC] AUGMENT - EC
def hourly_counts(data, hours=range(24)):
    """Count requested hours, retaining zero counts for hours without pickups."""
    return (data.groupby('Hour').size().reindex(hours, fill_value=0)
            .rename('Pickups').reset_index())


def base_counts(data):
    """# #[LOOP_VS_PANDAS] IDENTIFY & EXPLAIN"""
    # Compare a dictionary tally with an independent Pandas grouping.
    counts = {}
    for base in data['Base']:
        counts[base] = counts.get(base, 0) + 1
    grouped = data.groupby('Base').size().to_dict()
    if counts != grouped:
        raise ValueError('Counting methods disagree')
    result = pd.DataFrame(list(counts.items()), columns=['Base', 'Pickups'])
    return result.sort_values(['Pickups', 'Base'], ascending=[False, True])


# #[INPUT_CHECK] AUGMENT
def selection_message(bases, dates, selected):
    if not bases:
        return 'Select at least one dispatch base.'
    if not isinstance(dates, (tuple, list)):
        return 'Choose both a start and an end date.'
    try:
        start_date, end_date = dates
    except (TypeError, ValueError):
        return 'Choose both a start and an end date.'
    if type(start_date) is not date:
        return 'Choose a valid start date.'
    if type(end_date) is not date:
        return 'Choose a valid end date.'
    if start_date > end_date:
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


# #[MANUAL_CALC] AUGMENT - EC
def peak_hour(selected):
    """Calculate the maximum manually, cross-check it, and select the earliest tie."""
    counts = hourly_counts(selected, hours=sorted(selected['Hour'].unique()))
    maximum = 0
    for count in counts['Pickups']:
        if count > maximum:
            maximum = count
    pandas_maximum = counts['Pickups'].max()
    if maximum != pandas_maximum:
        raise ValueError('The two calculation methods disagree.')
    hour = counts.loc[counts['Pickups'] == maximum, 'Hour'].min()
    return int(hour), int(maximum)


def main():
    import streamlit as st
    import streamlit.components.v1 as components
    st.set_page_config(page_title='NYC Pickup Explorer', layout='wide')
    st.title('NYC Pickup Explorer | April 2014')
    st.write('For a transport planning student exploring where and when recorded Uber pickups occurred.')
    try:
        data = load_data()
    except (OSError, ValueError, KeyError) as error:
        st.error(f'Could not load the pickup dataset: {error}')
        return
    if data.empty:
        st.error('The dataset contains no usable pickup records.')
        return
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
        try:
            hour, maximum = peak_hour(selected)
        except ValueError as error:
            st.error(str(error))
            return
        st.write(f'One highest-count hour is {hour:02d}:00 with {maximum} pickups.')
    else:
        st.subheader('3. Where do selected pickups cluster?')
        st.caption('Blue to red indicates increasing relative density on this map, not noise or traffic levels.')
        components.html(make_map(selected).get_root().render(), height=540)
    st.download_button('Download matching pickups (CSV)', selected.to_csv(index=False),
                       file_name='selected_pickups.csv', mime='text/csv')
    st.caption('Source: supplied 3,000-row April 2014 sample. Counts are not citywide totals, current demand, safety, or noise measurements. Base codes are dispatch identifiers, not neighbourhoods. Date filters apply to calendar dates even for overnight windows.')


if __name__ == '__main__':
    main()

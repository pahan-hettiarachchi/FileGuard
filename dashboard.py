import sqlite3
from pathlib import Path
import pandas as pd
import streamlit as st

DB = Path(__file__).resolve().parent / 'fileguard.db'

st.set_page_config(page_title='FileGuard', layout='wide')
st.title('FileGuard | File Integrity Monitor')
st.caption('Observed file changes, not confirmed attacks. Times are UTC.')
st.button('Refresh data')  # A click reruns the script.

if not DB.exists():
    st.warning('Start monitor.py first to create the database.')
    st.stop()

try:
    with sqlite3.connect(DB) as conn:
        alerts = pd.read_sql_query(
            'SELECT * FROM alerts ORDER BY id DESC', conn
        )
        count = conn.execute('SELECT COUNT(*) FROM baseline').fetchone()[0]
except (sqlite3.Error, pd.errors.DatabaseError) as error:
    st.error(f'Database unavailable: {error}')
    st.stop()

cols = st.columns(4)
cols[0].metric('Monitored files', count)
for col, event in zip(cols[1:], ['CREATED', 'MODIFIED', 'DELETED']):
    col.metric(event.title(), int((alerts['event'] == event).sum()))

st.subheader('Change activity')
if not alerts.empty:
    st.bar_chart(alerts['event'].value_counts())

choice = st.selectbox(
    'Filter by event',
    ['ALL', 'CREATED', 'MODIFIED', 'DELETED']
)
view = alerts if choice == 'ALL' else alerts[alerts['event'] == choice]
st.dataframe(view, hide_index=True, use_container_width=True)
st.download_button(
    'Export CSV',
    view.to_csv(index=False),
    'fileguard_alerts.csv',
    'text/csv'
)
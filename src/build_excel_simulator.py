# Build the host pricing simulator workbook
import json
import sqlite3
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.worksheet.datavalidation import DataValidation

df = pd.read_csv('data/processed/listings_scored.csv').dropna(subset=['occupancy_est'])
ej = Path('data/processed/elasticity.json')
slope = json.load(open(ej))['slope'] if ej.exists() else -0.25

look = (df.groupby(['neighbourhood_cleansed', 'room_type'])
          .agg(median_price=('price', 'median'), occupancy=('occupancy_est', 'mean'), n=('price', 'size'))
          .reset_index())
look = look[look['n'] >= 5]

with sqlite3.connect('data/processed/airbnb.db') as conn:
    m = pd.read_sql('''SELECT CAST(SUBSTR(date, 6, 2) AS INTEGER) AS mon, AVG(available = 'f') AS occ
                       FROM calendar GROUP BY mon ORDER BY mon''', conn)
m['idx'] = m['occ'] / m['occ'].mean()
names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
m['month'] = m['mon'].map(lambda i: names[i - 1])

wb = Workbook()
sim = wb.active
sim.title = 'Simulator'
lk = wb.create_sheet('Lookup')
ls = wb.create_sheet('Lists')

lk.append(['neighbourhood', 'room_type', 'median_price', 'occupancy'])
for r in look.itertuples(index=False):
    lk.append([r.neighbourhood_cleansed, r.room_type, round(r.median_price, 2), round(r.occupancy, 4)])

hoods = sorted(look['neighbourhood_cleansed'].unique())
rooms = sorted(look['room_type'].unique())
ls.append(['neighbourhood', 'room_type', 'month', 'season_index'])
for i in range(max(len(hoods), len(m))):
    ls.append([hoods[i] if i < len(hoods) else None,
               rooms[i] if i < len(rooms) else None,
               m['month'].iloc[i] if i < len(m) else None,
               round(m['idx'].iloc[i], 3) if i < len(m) else None])

cells = {
    'A1': 'Host Pricing Simulator',
    'A3': 'Neighbourhood', 'B3': hoods[0],
    'A4': 'Room type', 'B4': rooms[0],
    'A5': 'Month', 'B5': 'Jan',
    'A6': 'Price change (percent)', 'B6': 0,
    'A7': 'Price sensitivity', 'B7': round(slope, 3),
    'A9': 'Base price (median)', 'B9': '=SUMIFS(Lookup!C:C,Lookup!A:A,B3,Lookup!B:B,B4)',
    'A10': 'Base occupancy', 'B10': '=SUMIFS(Lookup!D:D,Lookup!A:A,B3,Lookup!B:B,B4)',
    'A11': 'Season index', 'B11': '=SUMIFS(Lists!D:D,Lists!C:C,B5)',
    'A12': 'New price', 'B12': '=B9*(1+B6/100)',
    'A13': 'Expected occupancy', 'B13': '=MAX(0.02,MIN(0.95,B10*B11+B7*LN(1+B6/100)))',
    'A14': 'Expected monthly revenue', 'B14': '=B12*B13*30',
}
for k, v in cells.items():
    sim[k] = v
sim.column_dimensions['A'].width = 28
sim.column_dimensions['B'].width = 24


def dropdown(cell, col, n):
    d = DataValidation(type='list', formula1=f'=Lists!${col}$2:${col}${n + 1}', allow_blank=False)
    sim.add_data_validation(d)
    d.add(cell)


dropdown('B3', 'A', len(hoods))
dropdown('B4', 'B', len(rooms))
dropdown('B5', 'C', len(m))
num = DataValidation(type='decimal', operator='between', formula1='-50', formula2='100')
sim.add_data_validation(num)
num.add('B6')

sim['A17'], sim['B17'], sim['C17'], sim['D17'] = 'Price change %', 'Price', 'Occupancy', 'Monthly revenue'
for i, pct in enumerate(range(-30, 35, 5)):
    r = 18 + i
    sim[f'A{r}'] = pct
    sim[f'B{r}'] = f'=$B$9*(1+A{r}/100)'
    sim[f'C{r}'] = f'=MAX(0.02,MIN(0.95,$B$10*$B$11+$B$7*LN(1+A{r}/100)))'
    sim[f'D{r}'] = f'=B{r}*C{r}*30'

ch = LineChart()
ch.title = 'Monthly revenue vs price change'
ch.add_data(Reference(sim, min_col=4, min_row=17, max_row=30), titles_from_data=True)
ch.set_categories(Reference(sim, min_col=1, min_row=18, max_row=30))
sim.add_chart(ch, 'F3')

Path('excel').mkdir(exist_ok=True)
wb.save('excel/host_pricing_simulator.xlsx')
print('Saved excel/host_pricing_simulator.xlsx')
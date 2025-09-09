import csv
import datetime
from sqlalchemy import create_engine, Table, Column, Integer, String, Float, Date, MetaData, text

engine = create_engine('sqlite:///database.db', echo=True)
meta = MetaData()

stations = Table(
    'stations', meta,
    Column('id', Integer, primary_key=True, autoincrement=True),
    Column('station', String),
    Column('latitude', Float),
    Column('longitude', Float),
    Column('elevation', Float),
    Column('name', String),
    Column('country', String),
    Column('state', String),
)

measurements = Table(
    'measurements', meta,
    Column('id', Integer, primary_key=True, autoincrement=True),
    Column('station', String),
    Column('date', Date),
    Column('precip', Float),
    Column('tobs', Integer),
)

meta.create_all(engine)

def prepare_data(data):
    for row in data:
        try:
            row['date'] = datetime.datetime.strptime(row['date'], '%Y-%m-%d').date()
            row['precip'] = float(row['precip']) if row['precip'] else None
            row['tobs'] = int(row['tobs']) if row['tobs'] else None
        except KeyError as e:
            print(f"Błąd wiersza: {e}. Sprawdź, czy nagłówki kolumn w pliku CSV są poprawne")
            raise

with engine.begin() as conn:
    with open("clean_stations.csv", newline="", encoding="utf-8") as f:
        conn.execute(stations.insert(), list(csv.DictReader(f)))
    with open("clean_measure.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        try:
            conn.execute(measurements.insert(), prepare_data(reader))
        except Exception as e:
            print(f"Wystąpił błąd podczas wstawiania danych: {e}")
            raise

with engine.connect() as conn:
    rows = conn.execute(text("SELECT * FROM stations LIMIT 5")).fetchall()
    for row in rows:
        print(row)
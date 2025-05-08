import json
from configparser import ConfigParser
from pytz import timezone, UTC
from sqlalchemy import create_engine, MetaData, Table, select, Column, String, Engine, Column, String, Float, DateTime, \
    ForeignKey, func, Integer
from sqlalchemy.orm import sessionmaker, relationship, declarative_base
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.types import TypeDecorator, TEXT
from datetime import datetime, timedelta
from random import randrange
import numpy as np

configPath = 'dbConfig.ini'
Base = declarative_base()


class Metadata(Base):
    __tablename__ = 'Dataniz1_metadata'
    asset_id = Column('assetUid', String, primary_key=True)
    device_name = Column('assetType', String)

class Virtual(Base):
    __tablename__ = 'Dataniz1_virtual'
    id = Column(String, primary_key=True)
    payload = Column(JSONB)


def getEngine() -> Engine:
    config = ConfigParser()
    config.read(configPath)
    connectString: str = config['DATABASE']['connectionString']
    # print("connectString: "+connectString)
    try:
        engine = create_engine(url=connectString, pool_size=5, pool_recycle=3600, echo=False)
        return engine
    except:
        print(
            "Issue has occured during creation of engine. Suspected invalid connection string. Input anything to exit.")
        input()
        exit(-1)


def convert_pst(time):
    pst = timezone('US/Pacific')
    return time.replace(tzinfo=UTC).astimezone(pst)


def convert_liters_to_gallon(liters):
    return liters * 0.264172


def convert_moisture(value):
    return round(min(max((value / 1023) * 100, 0), 100), 2)

latestTS = randrange(1745305200,1745650800)
latest = datetime.fromtimestamp(latestTS)
earliest = datetime.fromtimestamp(1745218800)

def handle_query(session, query: str) -> str:
    def get_asset_id(name_fragment: str):
        return session.query(Metadata).filter(Metadata.device_name.ilike(f"%{name_fragment}%")).first()

    def get_sensor_data(asset_id: str, key: str, hours: int = None):
        # now = datetime.now()
        global latestTS
        global latest
        latestTS = randrange(1745305200,1745650800)
        latest = datetime.fromtimestamp(latestTS)
        session.flush()
        if hours:
            earliest = latest - timedelta(hours=hours)
            q = session.query(Virtual).filter(
                Virtual.payload['parent_asset_uid'].astext == asset_id,
                earliest.timestamp() <= Virtual.payload['timestamp'].astext.cast(Integer),
                Virtual.payload['timestamp'].astext.cast(Integer) <= latest.timestamp()
                )
        else:
            earliest = datetime.fromtimestamp(1745218800)
            q = session.query(Virtual).filter(
                Virtual.payload['parent_asset_uid'].astext == asset_id,
                earliest.timestamp() <= Virtual.payload['timestamp'].astext.cast(Integer)           
                )
        results = q.all()
        values = []
        for r in results:
            payload = r.payload
            if not isinstance(payload, dict):
                continue
            if payload.get("parent_asset_uid") != asset_id:
                continue
            val = payload.get(key)
            ts = payload.get('timestamp')
            if val is not None:
                try:
                    values.append((float(val), int(ts)))
                except (ValueError, TypeError):
                    continue
        return values

    query_lower = query.lower()

    def fridgeAvgMoisture():
        meta = get_asset_id("Fridge")
        if not meta:
            return "Fridge not found in metadata."
        values = get_sensor_data(meta.asset_id, "Moisture Meter - FridgeMoisture", hours=3)
        if not values:
            return "No valid moisture readings found."
        rh = [convert_moisture(v[0]) for v in values]
        avg = round(sum(rh) / len(rh), 2)
        return f"Average Relative Humidity in the last 3 hours: {avg}%"

    def dishwasherWaterConsumption():
        meta = get_asset_id("Dishwasher")
        if not meta:
            return "Dishwasher not found in metadata."
        values = get_sensor_data(meta.asset_id, "DishwasherWaterConsumptionMeter")
        if not values:
            return "No water readings found."
        gallons = [convert_liters_to_gallon(v[0]) for v in values]
        avg = round(sum(gallons) / len(gallons), 2)
        return f"Average water consumption per cycle: {avg} gallons"

    def deviceElectricity():
        all_meta = session.query(Metadata).all()
        usage = {}
        for meta in all_meta:
            values = None
            if meta.asset_id == get_asset_id("Fridge").asset_id:
                values = get_sensor_data(meta.asset_id, "ACS712 - Ammeter")
            elif meta.asset_id == get_asset_id("Dishwasher").asset_id:
                values = get_sensor_data(meta.asset_id, "DishwasherAmmeter")
            elif meta.asset_id == "b5ec9c7f-71ac-490f-96ca-1690a899faf0": # cloned fridge
                values = get_sensor_data(meta.asset_id, "sensor 3 b5ec9c7f-71ac-490f-96ca-1690a899faf0")
            if values:
                vals = [v[0] for v in values] # amp vals
                ts = [v[1] for v in values].sort(reverse=True) # timestamps (seconds)
                # maxts = max(ts) 
                # mints = min([ts]) 
                # print('maxts:', maxts)
                # timediff = maxts-mints
                # print('mints:', mints)
                # print('time difference:',timediff)
                amp_vals = sum(vals) # amps across all updates
                amp_rate = amp_vals/len(vals) # average amps per update
                # print('amp rate:', amp)
                # update_rate = len(vals) / (timediff) # rate of updates per second
                time_diff = lambda nums: [nums[i] - nums[i+1] for i in range(len(nums) - 1)] if len(nums) >= 2 else []
                time_diffs = time_diff(ts)
                update_rate = len(vals)/time_diffs
                # print('update rate:', update_rate)
                # amps = amp*update_rate # amp-seconds = (total amps)*(update/sec)
                # print('amp-sec:', amps)
                
                usage[meta.device_name] = amp_vals
        if not usage:
            return "No electricity readings found."
        top = max(usage.items(), key=lambda x: x[1])
        amps = top[1]
        amphr = amps / 60 / 60 # from amp-seconds to minutes to hours 
        volts = 110 # typical US voltage for appliances (btw. 110-120)
        kilowatts = (amphr * volts)/1000 #kilowatt-hours
        return f"Device with highest electricity usage: {top[0]} ({kilowatts:.5f} kWh)"

    # Moisture query
    if "moisture" in query_lower and "fridge" in query_lower:
        return fridgeAvgMoisture()

    # Water consumption query
    elif "water consumption" in query_lower and "dishwasher" in query_lower:
        return dishwasherWaterConsumption()

    # Electricity usage query
    elif "electricity" in query_lower:
        return deviceElectricity()

    return None


class DBCache:
    def __init__(self):
        engine = getEngine()
        Session = sessionmaker(bind=engine)
        session = Session()
        validQueries = ['What is the average moisture inside my kitchen fridge in the past three hours?',
                        'What is the average water consumption per cycle in my smart dishwasher?',
                        'Which device consumed more electricity among my three IoT devices (two refrigerators and a dishwasher)?',
                        ]
        self.cachedResponses = []
        for query in validQueries:
            response = handle_query(session, query)
            self.cachedResponses.append(response)
        session.close()

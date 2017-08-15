#!/usr/bin/python3

import mysql.connector
import configparser

def createDatabaseConnection():
    config = configparser.RawConfigParser(allow_no_value=True)
    config.read('/home/geir/crossbar/hello/database.ini')

    connection = mysql.connector.connect(user=config.get('database','user'),
                                         database=config.get('database','database'),
                                         password=config.get('database','password'),
                                         host=config.get('database','host'))
    connection.time_zone = '+00:00'
    return connection


def addMeasurement(connection, location, temperature, timestamp, regtime):
    cursor = connection.cursor()
    query = ("INSERT into weather (location, temperature, timestamp, registered_time) "
             "VALUES (%(loc)s, %(temp)s, %(timestamp)s, %(reg)s )")
    data = { 'loc': location,
             'temp': temperature,
             'timestamp': timestamp,
             'reg' : regtime }

    cursor.execute(query, data)
    cursor.close()
    connection.commit()

 
def addPressureMeasurement(connection, identifier, pressure, timestamp):
    cursor = connection.cursor()
    data = { 'location': identifier,
             'pressure': pressure,
             'timestamp': timestamp }

    query =  ("insert into pressure (location, pressure, timestamp) VALUES (%(location)s, %(pressure)s, %(timestamp)s)")

    cursor.execute(query, data)
    cursor.close()
    connection.commit()


def addHumidityMeasurement(connection, identifier, humidity, timestamp):
    cursor = connection.cursor()
    data = { 'location': identifier,
             'humidity': humidity,
             'timestamp': timestamp }

    query =  ("insert into humidity (location, humidity, timestamp) VALUES (%(location)s, %(humidity)s, %(timestamp)s)")

    cursor.execute(query, data)
    cursor.close()
    connection.commit()


def addLatestWeather(connection, location, temperature, timestamp, regtime):
    cursor = connection.cursor()
    data = { 'location' : location }
    query = ("select temperature, timestamp from latest_weather where location like %(location)s order by id desc limit 1")
    cursor.execute(query, data)
    rows = cursor.fetchall()
    if (len(rows) == 0):
           query = ("INSERT into latest_weather (location, temperature, timestamp, registered_time) "
                    "VALUES (%(loc)s, %(temp)s, %(timestamp)s, %(reg)s )")
           data = { 'loc': location,
                    'temp': temperature,
                    'timestamp': timestamp,
                    'reg' : regtime }

           cursor.execute(query, data)
           cursor.close()
    else:
        for (temp, ts) in rows:
            if (int(ts) < timestamp):
                query2 = ("update latest_weather set temperature = %(temp)s, timestamp = %(timestamp)s, registered_time = %(regtime)s where location like %(loc)s" )
                data2 = {
                    'loc' : location,
                    'temp' : temperature,
                    'timestamp' : timestamp,
                    'regtime' : regtime
                }

                cursor.execute(query2, data2)
                cursor.close()
    connection.commit()


def addUptime(connection, new_uptime, identifier, version, ip): 
    cursor = connection.cursor()
    data = { 'addr' : identifier }
    query = ("SELECT id, uptime from uptimedata where address like %(addr)s order by id desc limit 1")
    cursor.execute(query, data)
    rows = cursor.fetchall()
    if (len(rows) == 0):
        query2 = ("insert into uptimedata (address, uptime,version, network_address) values(%(addr)s, %(uptime)s, %(version)s, %(ip)s)")
        data2 = {
            'addr' : identifier,
            'uptime' : new_uptime,
            'version': version,
            'ip' : ip
        }
        cursor.execute(query2, data2)
    else:
        for (tid, uptime) in rows:
            if (int(uptime) > int(new_uptime)):
                query2 = ("insert into uptimedata (address, uptime,version, network_address) values(%(addr)s, %(uptime)s, %(version)s, %(ip)s)")
                data2 = { 
                    'addr' : identifier,
                    'uptime' : new_uptime,
                    'version': version,
                    'ip'     : ip
                    }
                cursor.execute(query2, data2)
            else:
                query2 = ("update uptimedata set uptime = %(uptime)s, version = %(version)s, network_address=%(ip)s where id = %(id)s")
                data2 = { 
                    'uptime' : new_uptime,
                    'version': version,
                    'ip' : ip,
                    'id' : tid
                    }
                cursor.execute(query2, data2)
    cursor.close()
    connection.commit()


def getLocations(connection):
    retval = []
    cursor = connection.cursor()
    query = ("select location, location_name from locations")
    cursor.execute(query)
    for (location, name) in cursor:
        data = { 'id' : location,
                 'name': name
                 }
        retval.append(data)
    return retval

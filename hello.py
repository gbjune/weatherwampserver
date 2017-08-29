from twisted.internet.defer import inlineCallbacks
from twisted.logger import Logger

from autobahn.twisted import util
from autobahn.twisted.wamp import ApplicationSession
from autobahn.wamp.exception import ApplicationError
from autobahn.wamp import auth
from uptime import uptime
import traceback
import mydatabase
import calendar
import time

class AppSession(ApplicationSession):

    log = Logger()

    clientIds = []

    def onConnect(self):
        self.log.info("onConnect")
        self.join(u"realm1", [u"wampcra"], u"geir")
    
    def onChallenge(self, challenge):
        self.log.info("Challenge accepted")
        if challenge.method == u"wampcra":
            signature = auth.compute_wcs(u"secret".encode("utf8"),
                                         challenge.extra['challenge'].encode("utf8"))
            return signature.decode('ascii')

    @inlineCallbacks
    def onJoin(self, details):
        self.dbConnection = mydatabase.createDatabaseConnection()
        def register(deviceId):
            self.log.info("register called with {deviceid}", deviceid=deviceId)
            if not (deviceId in self.clientIds):
                self.clientIds.append(deviceId)

        def heartbeat(deviceId):
            self.log.info("heartbeat called for {deviceId}", deviceId=deviceId)

        def logUptime(deviceId, uptime, version, ip):
            self.log.info("uptime called for {deviceId}, {uptime}, {version}, {ip}",
                          deviceId=deviceId, uptime=uptime, version=version, ip=ip)
            mydatabase.addUptime(self.dbConnection,
                                 uptime,
                                 deviceId,
                                 version,
                                 ip)

        def logPressure(sensorid, pressure, timeOffset):
            self.log.info("Log pressure sensor {} pressure {} offset {}".format(
                sensorid, pressure, timeOffset))
            measureTime = (calendar.timegm(time.gmtime()) - timeOffset)
            mydatabase.addPressureMeasurement(self.dbConnection,
                                              sensorid,
                                              pressure,
                                              measureTime)


        def logTemperature(sensorid, temperature, timeOffset):
            self.log.info("Log Temperature sensor {} temperature {} offset {}".format(sensorid, temperature, timeOffset))
            measureTime = (calendar.timegm(time.gmtime()) - timeOffset)
            mydatabase.addMeasurement(self.dbConnection,
                                      sensorid,
                                      float(temperature),
                                      measureTime,
                                      measureTime + timeOffset)
            mydatabase.addLatestWeather(self.dbConnection,
                                        sensorid,
                                        float(temperature),
                                        measureTime,
                                        measureTime + timeOffset)

        yield self.register(register, u'com.geirbjune.weather.register')
        yield self.register(heartbeat, u'com.geirbjune.weather.heartbeat')
        yield self.register(logUptime, u'com.geirbjune.weather.logUptime')
        yield self.register(logTemperature, u'com.geirbjune.weather.logTemperature')
        yield self.register(logPressure, u'com.geirbjune.weather.logPressure')

        self.log.info("registered functions")

        

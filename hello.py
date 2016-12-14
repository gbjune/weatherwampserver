from twisted.internet.defer import inlineCallbacks
from twisted.logger import Logger

from autobahn.twisted.util import sleep
from autobahn.twisted.wamp import ApplicationSession
from autobahn.wamp.exception import ApplicationError
from autobahn.wamp import auth
from uptime import uptime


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

        def register(deviceId):
            self.log.info("register called with {deviceid}", deviceid=deviceId)
            if not (deviceId in self.clientIds):
                self.clientIds.append(deviceId)

        def heartbeat(deviceId):
            self.log.info("heartbeat called for {deviceId}", deviceId=deviceId)
            
            
        yield self.register(register, 'com.geirbjune.weather.register')
        yield self.register(heartbeat, 'com.geirbjune.weather.heartbeat')
        self.log.info("procedure register registered")

        while True:
            starttime = uptime()
            if (len(self.clientIds) > 0):
                for device in self.clientIds:
                    try:
                        prefix = u"com.geirbjune.utils.{}".format(device)
                        upt = yield self.call(u"{}.uptime".format(prefix))
                        ip = yield self.call(u"{}.ip".format(prefix))
                        rev = yield self.call(u"{}.revision".format(prefix))
                        self.log.info("IP is: {}, uptime={}, revision={}".format(ip, upt, rev))
                        
                    except Exception as e:
                        self.log.info("Exception: {e}", e=e)
                        self.clientIds.remove(device)
            else:
                self.log.info("No clients registered")
            endtime = uptime()
            sleeptime = 30 - (endtime - starttime)
            self.log.info("Sleeping {}".format(int(sleeptime * 100) / 100))
            if (sleeptime > 0):
                yield sleep(sleeptime)

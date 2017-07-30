from twisted.internet.defer import inlineCallbacks
from twisted.logger import Logger

from autobahn.twisted import util
from autobahn.twisted.wamp import ApplicationSession
from autobahn.wamp.exception import ApplicationError
from autobahn.wamp import auth
from uptime import uptime
import traceback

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


        yield self.register(register, u'com.geirbjune.weather.register')
        yield self.register(heartbeat, u'com.geirbjune.weather.heartbeat')
        self.log.info("procedure register registered")

        

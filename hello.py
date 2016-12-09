###############################################################################
#
# Copyright (c) Crossbar.io Technologies GmbH and/or collaborators. All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#
# 1. Redistributions of source code must retain the above copyright notice,
# this list of conditions and the following disclaimer.
#
# 2. Redistributions in binary form must reproduce the above copyright notice,
# this list of conditions and the following disclaimer in the documentation
# and/or other materials provided with the distribution.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
# AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
# IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
# ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE
# LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
# CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
# SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
# INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
# CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
# ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
# POSSIBILITY OF SUCH DAMAGE.
#
###############################################################################

from twisted.internet.defer import inlineCallbacks
from twisted.logger import Logger

from autobahn.twisted.util import sleep
from autobahn.twisted.wamp import ApplicationSession
from autobahn.wamp.exception import ApplicationError


class AppSession(ApplicationSession):

    log = Logger()

    clientIds = []
    
    @inlineCallbacks
    def onJoin(self, details):

        def register(deviceId):
            self.log.info("register called with {deviceid}", deviceid=deviceId)
            self.clientIds.append(deviceId)

            
        yield self.register(register, 'com.geirbjune.weather.register')
        self.log.info("procedure register registered")

        while True:
            if (len(self.clientIds) > 0):
                for device in self.clientIds:
                    try:
                        res = yield self.call(u'com.geirbjune.utils.{}.uptime'.format(device))
                        self.log.info("Uptime is: {res}", res=res)
                        res = yield self.call(u'com.geirbjune.utils.{}.ip'.format(device))
                        self.log.info("IP is: {res}", res=res)
                        
                    except Exception as e:
                        self.log.info("Exception: {e}", e=e)
                        self.clientIds.remove(device)
            else:
                self.log.info("No clients registered")
            self.log.info("Sleeping")
            yield sleep(5)

const aedes = require('aedes')(), http = require('http').createServer(), { WebSocketServer, createWebSocketStream } = require('ws');
new WebSocketServer({ server: http }).on('connection', ws => aedes.handle(createWebSocketStream(ws)));
http.listen(1884, '127.0.0.1', () => console.log('mqtt up'));

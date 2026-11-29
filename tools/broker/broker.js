const aedes=require('aedes')();const {WebSocketServer,createWebSocketStream}=require('ws');const http=require('http');
const port=+process.argv[2]||8883;
const server=http.createServer();const wss=new WebSocketServer({server,path:'/mqtt',handleProtocols:p=>p.has('mqtt')?'mqtt':false});
wss.on('connection',ws=>{aedes.handle(createWebSocketStream(ws))});server.listen(port,'127.0.0.1',()=>console.log('broker up',port));

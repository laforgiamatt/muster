import {io} from 'socket.io-client'
let socket
window.watchProfile=({origin,ticket,revision})=>{
 socket?.disconnect()
 const status=document.getElementById('liveStatus')
 socket=io(origin,{auth:{ticket},transports:['websocket'],reconnection:false,forceNew:true})
 socket.on('profile:changed',next=>{
  if(next>revision)status.textContent='Display name changed on another device. Reload before editing.'
 })
 const offline=()=>{status.textContent='Live notices paused. Reload for the latest display name.'}
 socket.on('connect',()=>{status.textContent='Live profile notices on'})
 socket.on('connect_error',offline)
 socket.on('disconnect',offline)
}

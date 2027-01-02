import {execFileSync} from 'node:child_process'
import {existsSync, readFileSync, writeFileSync, mkdirSync} from 'node:fs'
import {join, resolve} from 'node:path'
import {homedir} from 'node:os'
import {randomUUID} from 'node:crypto'
import {MongoClient} from 'mongodb'

const windows=process.platform==='win32'
export const dataFolder=join(windows ? process.env.LOCALAPPDATA || join(homedir(),'AppData','Local') :
  join(homedir(),'Library','Application Support'),'Muster Local')
const locator=join(dataFolder,'connection-path.txt')

function chooseFile(){
  const prompt='Choose the private atlas.env file you downloaded for Muster'
  if(windows){
    const script=`[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
Add-Type -AssemblyName System.Windows.Forms
$d=New-Object System.Windows.Forms.OpenFileDialog
$d.Title='${prompt}'
$d.Filter='Atlas configuration (*.env)|*.env|All files (*.*)|*.*'
if($d.ShowDialog() -eq 'OK'){[Console]::WriteLine($d.FileName)}`
    return execFileSync('powershell.exe',['-NoProfile','-STA','-Command',script],{encoding:'utf8'}).trim()
  }
  if(process.platform==='darwin')
    return execFileSync('/usr/bin/osascript',['-e','POSIX path of (choose file with prompt "'+prompt+'")'],{encoding:'utf8'}).trim()
  return ''
}

export function readAtlas(){
  mkdirSync(dataFolder,{recursive:true,mode:0o700})
  let file=resolve('../atlas.env')
  if(!existsSync(file)&&existsSync(locator))file=readFileSync(locator,'utf8').trim()
  if(!file||!existsSync(file)){
    console.log('Choose atlas.env in the file picker. Keep this file private.')
    try{file=chooseFile()}catch{file=''}
  }
  if(!file)throw Error('CONFIG')
  const text=readFileSync(file,'utf8').trim()
  const uri=text.match(/^MONGODB_URI=(mongodb\+srv:\/\/[^\s]+)$/)?.[1]
  if(!uri)throw Error('CONFIG')
  const parsed=new URL(uri)
  if(!parsed.hostname.endsWith('.mongodb.net')||!parsed.username||!parsed.password)throw Error('CONFIG')
  return {uri,file}
}

export async function testAtlas(uri){
  const client=new MongoClient(uri,{tls:true,serverSelectionTimeoutMS:15000})
  const filter={_id:'muster-check-'+randomUUID(),test:'connection'}
  try{
    await client.connect()
    const database=client.db('muster')
    await database.command({ping:1})
    const users=database.collection('users')
    await users.insertOne(filter)
    try{
      if(!await users.findOne(filter))throw Error('READ')
    }finally{
      if((await users.deleteOne(filter)).deletedCount!==1)throw Error('DELETE')
    }
    if(await users.findOne(filter))throw Error('CLEANUP')
    console.log('PASS - connected, wrote, read and removed the test record.')
  }finally{await client.close()}
}

export function remember(file){writeFileSync(locator,file,{mode:0o600})}
export function openApp(){
  try{
    if(windows)execFileSync('rundll32.exe',['url.dll,FileProtocolHandler','http://localhost:8787/'])
    else if(process.platform==='darwin')execFileSync('/usr/bin/open',['http://localhost:8787/'])
  }catch{console.log('Open http://localhost:8787 in your browser.')}
}

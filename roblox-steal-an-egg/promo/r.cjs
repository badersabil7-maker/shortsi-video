const {chromium}=require('playwright'),fs=require('fs'),http=require('http');const[,,mode,a,b,port]=process.argv;
(async()=>{const s=http.createServer((q,r)=>{const f=__dirname+q.url;if(!fs.existsSync(f)){r.statusCode=404;return r.end()}r.setHeader('content-type',f.endsWith('js')?'text/javascript':f.endsWith('html')?'text/html':'application/octet-stream');r.end(fs.readFileSync(f))}).listen(+port||8130);
const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await br.newPage({viewport:{width:1080,height:1920}});p.on('console',m=>m.type()=='error'&&console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://localhost:${+port||8130}/film.html`);await p.waitForFunction('window.done',{timeout:60000});if(mode!="stills")0;else console.log(await p.evaluate("CUTS.join()"));
const snap=async(t,f)=>fs.writeFileSync(f,Buffer.from(await p.evaluate(t=>{at(t);return jpg()},t),'base64'));
if(mode=='stills'){fs.mkdirSync('st',{recursive:true});let i=0;for(const t of a.split(',')){const w=Date.now();await snap(+t,`st/${String(i++).padStart(2,'0')}.jpg`);console.log(t,Date.now()-w)}}
else{fs.mkdirSync('fr',{recursive:true});const n=Math.round(30*await p.evaluate("DUR"));for(let i=+a;i<n;i+=+b)await snap(i/30,`fr/${String(i).padStart(4,'0')}.jpg`)}
await br.close();s.close()})()

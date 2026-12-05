"""Audio & video engines: ffmpeg.wasm (lazy) + native recorders/generators."""
from common import E, row, show

TPL = '''<div class="panel">
  <div class="drop" id="drop"><input type="file"><div class="big">🎬</div><strong>{{{{ui.drop_file}}}}</strong><span>{accept_label} · {{{{ui.local_only}}}}</span></div>
  <ul class="files" id="info"></ul>
  <video id="vp" controls playsinline style="display:none;width:100%;max-height:360px;border-radius:12px;margin-top:10px;background:#000"></video>
  <audio id="ap" controls style="display:none;width:100%;margin-top:10px"></audio>
</div>
<div class="panel" id="set" style="display:none">
{opts}
  <div class="btns"><button class="btn" id="go">{action}</button></div>
  <div style="height:8px;border-radius:4px;background:var(--surface-2);overflow:hidden;margin-top:12px;display:none" id="pw"><div id="pb" style="height:100%;width:0;background:var(--accent);transition:width .2s"></div></div>
  <p class="muted small" id="msg" style="margin:8px 0 0"></p>
  <p class="muted small">{{{{ffnote}}}}</p>
</div>
<div class="panel" id="results" style="display:none"><ul class="files" id="res"></ul><div id="play"></div></div>
<script>
(()=>{{ const {{$,dropzone,fmtBytes,baseName,resultList,toast,opts,bindOpts,applyPresets,ffmpeg}} = T;
let file=null, dur=0; const R=resultList($('#res'),null,'');
const build = {fn};
applyPresets(); bindOpts(()=>opts());
dropzone($('#drop'), {{ accept:'{accept}', onFiles: fs => {{ file=fs[0]; R.clear(); $('#results').style.display='none';
  $('#info').innerHTML='<li><span class="fi">🎞️</span><span class="name"></span><span class="meta">'+fmtBytes(file.size)+'</span></li>'; $('#info .name').textContent=file.name;
  const isV=file.type.startsWith('video/')||/\\.(mp4|mov|mkv|webm|avi|m4v|3gp|flv|wmv|gif)$/i.test(file.name); const el=isV?$('#vp'):$('#ap'); $('#vp').style.display='none'; $('#ap').style.display='none';
  if(!/\\.gif$/i.test(file.name)){{ el.src=URL.createObjectURL(file); el.style.display=''; el.onloadedmetadata=()=>{{ dur=el.duration||0; const e2=document.querySelector('[data-opt=end]'); if(e2 && !e2.value) e2.value=dur.toFixed(1); }}; }}
  $('#set').style.display=''; opts(); if(file.size>300*1024*1024) toast(UI.mb_warn); }} }});
$('#go').onclick = async () => {{ if(!file) return; $('#go').disabled=true; $('#pw').style.display=''; $('#pb').style.width='0';
  try{{ $('#msg').textContent='⏳ '+UI.tool_load; const ff=await ffmpeg(); const o=opts(); const ext=(file.name.match(/\\.(\\w+)$/)||[,'bin'])[1].toLowerCase(); const inName='input.'+ext;
    const job=build(o, inName, file, dur); ff.on('progress',({{progress}})=>{{ $('#pb').style.width=Math.min(100,Math.max(0,progress*100))+'%'; }}); let lastLog=''; ff.on('log',({{message}})=>{{ lastLog=message; }});
    $('#msg').textContent='⏳ '+UI.processing; await ff.writeFile(inName, new Uint8Array(await file.arrayBuffer()));
    const code=await ff.exec(job.args); const data=await ff.readFile(job.out).catch(()=>null); try{{ await ff.deleteFile(inName); await ff.deleteFile(job.out); }}catch(e){{}}
    if(!data||!data.length) throw new Error((code?'ffmpeg error: ':'')+lastLog);
    const blob=new Blob([data.buffer],{{type:job.mime}}); const name=baseName(file.name)+job.suffix+'.'+job.out.split('.').pop();
    R.add(name, blob, fmtBytes(blob.size)); $('#results').style.display=''; const u=URL.createObjectURL(blob);
    $('#play').innerHTML = job.mime.startsWith('video/') ? `<video src="${{u}}" controls playsinline style="width:100%;max-height:360px;border-radius:12px;margin-top:10px"></video>` : job.mime.startsWith('audio/') ? `<audio src="${{u}}" controls style="width:100%;margin-top:10px"></audio>` : job.mime==='image/gif' ? `<img src="${{u}}" style="max-width:100%;border-radius:12px;margin-top:10px">` : '';
    $('#msg').textContent=''; $('#pb').style.width='100%'; }}
  catch(e){{ console.warn(e); $('#msg').innerHTML='<span class="err">⚠️ '+T.esc(e.message||String(e))+'</span>'; }}
  $('#go').disabled=false; }};
}})();
</script>
'''
FFNOTE = 'Processing uses FFmpeg compiled to WebAssembly. The first run downloads the engine (~30 MB); large videos can take a while.'

def tool(e, fn, opts, action, accept='video/*,audio/*', accept_label='=MP4, MOV, MKV, WEBM, AVI, MP3, WAV, M4A…', kinds='video audio'):
    e.en['ffnote'] = FFNOTE
    e.write(TPL.format(fn=fn.strip(), opts=opts, action=e.s('action', action), accept=accept, accept_label=e.s('accept', accept_label)), howto='file', accept=kinds)

VFMT = {'mp4': ('video/mp4', ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-c:a', 'aac', '-b:a', '128k', '-pix_fmt', 'yuv420p', '-movflags', '+faststart']),
        'webm': ('video/webm', ['-c:v', 'libvpx', '-b:v', '1M', '-deadline', 'realtime', '-cpu-used', '8', '-c:a', 'libvorbis']),
        'mov': ('video/quicktime', ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-c:a', 'aac', '-pix_fmt', 'yuv420p']),
        'mkv': ('video/x-matroska', ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-c:a', 'aac']),
        'avi': ('video/x-msvideo', ['-c:v', 'mpeg4', '-q:v', '5', '-c:a', 'libmp3lame'])}
AFMT = {'mp3': ('audio/mpeg', ['-vn', '-c:a', 'libmp3lame', '-b:a', '{br}k']), 'wav': ('audio/wav', ['-vn', '-c:a', 'pcm_s16le']), 'm4a': ('audio/mp4', ['-vn', '-c:a', 'aac', '-b:a', '{br}k']),
        'ogg': ('audio/ogg', ['-vn', '-c:a', 'libvorbis', '-q:a', '5']), 'opus': ('audio/ogg', ['-vn', '-c:a', 'libopus', '-b:a', '{br}k']), 'flac': ('audio/flac', ['-vn', '-c:a', 'flac']), 'aac': ('audio/aac', ['-vn', '-c:a', 'aac', '-b:a', '{br}k'])}
import json as _j

e = E('vconvert')
tool(e, r'''(o,inp) => { const F=''' + _j.dumps({k: v for k, v in VFMT.items()}) + '''; const [mime,args]=F[o.fmt]; const sc=o.res!=='keep'?['-vf',`scale=-2:${o.res}`]:[]; return {args:['-i',inp,...sc,...args,'out.'+o.fmt], out:'out.'+o.fmt, mime, suffix:''}; }''',
 e.seg('fmt', [(k, '=' + k.upper()) for k in VFMT]) + row(e.sel('res', 'Resolution', [('keep', 'Keep original'), ('1080', '=1080p'), ('720', '=720p'), ('480', '=480p'), ('360', '=360p')])), '🔄 Convert video')

e = E('aconvert')
tool(e, r'''(o,inp) => { const F=''' + _j.dumps(AFMT) + '''; const [mime,a]=F[o.fmt]; const args=a.map(x=>x.replace('{br}',o.br)); return {args:['-i',inp,...args,'out.'+o.fmt], out:'out.'+o.fmt, mime, suffix:''}; }''',
 e.seg('fmt', [(k, '=' + k.upper()) for k in AFMT]) + row(e.sel('br', 'Bitrate', [('320', '=320 kbps'), ('256', '=256 kbps'), ('192', '=192 kbps'), ('128', '=128 kbps'), ('96', '=96 kbps'), ('64', '=64 kbps')], '192')), '🔄 Convert audio')

e = E('vcompress')
tool(e, r'''(o,inp) => { const vf=o.res!=='keep'?['-vf',`scale=-2:'min(${o.res},ih)'`]:[]; return {args:['-i',inp,...vf,'-c:v','libx264','-preset',o.speed,'-crf',String(o.crf),'-c:a','aac','-b:a',o.ab+'k','-pix_fmt','yuv420p','-movflags','+faststart','out.mp4'], out:'out.mp4', mime:'video/mp4', suffix:'-compressed'}; }''',
 e.rng('crf', 'Compression (higher = smaller file)', 18, 40, 28, 1, '') + row(e.sel('res', 'Max resolution', [('keep', 'Keep original'), ('1080', '=1080p'), ('720', '=720p'), ('480', '=480p'), ('360', '=360p')], '720'),
 e.sel('ab', 'Audio bitrate', [('128', '=128 kbps'), ('96', '=96 kbps'), ('64', '=64 kbps')], '96'), e.sel('speed', 'Speed', [('ultrafast', 'Fastest'), ('veryfast', 'Fast'), ('medium', 'Best compression')], 'veryfast')), '🗜️ Compress video', accept='video/*', kinds='video')

e = E('mtrim')
tool(e, r'''(o,inp,f) => { const ext=(f.name.match(/\.(\w+)$/)||[,'mp4'])[1].toLowerCase(); const isA=f.type.startsWith('audio/')||/^(mp3|wav|m4a|ogg|flac|aac|opus)$/.test(ext);
  const out='out.'+(isA?ext:'mp4'); const enc=o.fast?['-c','copy']:(isA?[]:['-c:v','libx264','-preset','veryfast','-crf','22','-c:a','aac']);
  return {args:['-ss',String(o.start||0),'-i',inp,'-t',String(Math.max(0.1,(o.end||0)-(o.start||0))),...enc,out], out, mime:isA?(f.type||'audio/mpeg'):'video/mp4', suffix:'-trimmed'}; }''',
 row(e.num('start', 'Start (seconds)', 0, 'step="0.1" min="0"'), e.num('end', 'End (seconds)', '', 'step="0.1" min="0"')) + e.chk('fast', 'Fast mode (no re-encoding, cuts at nearest keyframe)', True), '✂️ Trim')

e = E('mextract')
tool(e, r'''(o,inp) => { const F={mp3:['audio/mpeg',['-vn','-c:a','libmp3lame','-b:a','192k']],wav:['audio/wav',['-vn','-c:a','pcm_s16le']],m4a:['audio/mp4',['-vn','-c:a','aac','-b:a','192k']],ogg:['audio/ogg',['-vn','-c:a','libvorbis']]}; const [m,a]=F[o.fmt]; return {args:['-i',inp,...a,'out.'+o.fmt], out:'out.'+o.fmt, mime:m, suffix:''}; }''',
 e.seg('fmt', [('mp3', '=MP3'), ('wav', '=WAV'), ('m4a', '=M4A'), ('ogg', '=OGG')]), '🎵 Extract audio', accept='video/*', kinds='video')

e = E('vmute')
tool(e, r'''(o,inp) => ({args:['-i',inp,'-c:v','copy','-an','out.mp4'], out:'out.mp4', mime:'video/mp4', suffix:'-muted'})''', '', '🔇 Remove audio', accept='video/*', kinds='video')

e = E('vspeed')
tool(e, r'''(o,inp,f) => { const s=+o.s; let at=[]; let x=s; while(x>2){ at.push('atempo=2.0'); x/=2; } while(x<0.5){ at.push('atempo=0.5'); x/=0.5; } at.push('atempo='+x.toFixed(4));
  const isA=f.type.startsWith('audio/'); if(isA) return {args:['-i',inp,'-filter:a',at.join(','),'out.mp3'], out:'out.mp3', mime:'audio/mpeg', suffix:'-'+s+'x'};
  return {args:['-i',inp,'-filter_complex',`[0:v]setpts=${(1/s).toFixed(4)}*PTS[v];[0:a]${at.join(',')}[a]`,'-map','[v]','-map','[a]?','-c:v','libx264','-preset','veryfast','-crf','23','out.mp4'], out:'out.mp4', mime:'video/mp4', suffix:'-'+s+'x'}; }''',
 e.seg('s', [('0.25', '=0.25×'), ('0.5', '=0.5×'), ('0.75', '=0.75×'), ('1.25', '=1.25×'), ('1.5', '=1.5×'), ('2', '=2×'), ('3', '=3×'), ('4', '=4×')], '2'), '⏩ Change speed')

e = E('vrotate')
tool(e, r'''(o,inp) => { const vf={r90:'transpose=1',l90:'transpose=2',r180:'transpose=1,transpose=1',fh:'hflip',fv:'vflip'}[o.r]; return {args:['-i',inp,'-vf',vf,'-c:v','libx264','-preset','veryfast','-crf','22','-c:a','copy','out.mp4'], out:'out.mp4', mime:'video/mp4', suffix:'-rotated'}; }''',
 e.seg('r', [('r90', '↻ 90°'), ('l90', '↺ 90°'), ('r180', '180°'), ('fh', '↔ Flip horizontal'), ('fv', '↕ Flip vertical')]), '🔃 Apply', accept='video/*', kinds='video')

e = E('vresize')
tool(e, r'''(o,inp) => { const vf=o.mode==='h'?`scale=-2:${o.h}`:o.mode==='pad'?`scale=${o.w}:${o.h}:force_original_aspect_ratio=decrease,pad=${o.w}:${o.h}:(ow-iw)/2:(oh-ih)/2:${o.bg.replace('#','0x')}`:`scale=${o.w}:${o.h}:force_original_aspect_ratio=increase,crop=${o.w}:${o.h}`;
  return {args:['-i',inp,'-vf',vf,'-c:v','libx264','-preset','veryfast','-crf','22','-c:a','copy','out.mp4'], out:'out.mp4', mime:'video/mp4', suffix:'-resized'}; }''',
 e.seg('mode', [('h', 'Scale by height'), ('pad', 'Fit into size (add bars)'), ('crop', 'Fill size (crop)')]) + row(show('mode=pad|crop', e.num('w', 'Width', 1080)), e.num('h', 'Height', 1920), show('mode=pad', e.color('bg', 'Bar color', '#000000'))), '📐 Resize video', accept='video/*', kinds='video')

e = E('v2gif')
tool(e, r'''(o,inp) => { const ss=['-ss',String(o.start||0)], t=o.len>0?['-t',String(o.len)]:[]; const f=`fps=${o.fps},scale=${o.w}:-1:flags=lanczos`;
  return {args:[...ss,...t,'-i',inp,'-vf',`${f},split[a][b];[a]palettegen=max_colors=${o.colors}[p];[b][p]paletteuse=dither=bayer`,'-loop','0','out.gif'], out:'out.gif', mime:'image/gif', suffix:''}; }''',
 row(e.num('start', 'Start (seconds)', 0, 'step="0.1"'), e.num('len', 'Length (seconds)', 5, 'step="0.1"'), e.sel('fps', 'Frames per second', [('8', '=8'), ('10', '=10'), ('12', '=12'), ('15', '=15'), ('20', '=20')], '12'),
     e.sel('w', 'Width', [('240', '=240 px'), ('320', '=320 px'), ('480', '=480 px'), ('640', '=640 px'), ('800', '=800 px')], '480'), e.sel('colors', 'Colors', [('256', '=256'), ('128', '=128'), ('64', '=64'), ('32', '=32')], '256')), '🎞️ Create GIF', accept='video/*', kinds='video')

e = E('gif2mp4')
tool(e, r'''(o,inp) => ({args:['-i',inp,'-movflags','+faststart','-pix_fmt','yuv420p','-vf','scale=trunc(iw/2)*2:trunc(ih/2)*2','-c:v','libx264','-preset','veryfast','-crf','22','out.mp4'], out:'out.mp4', mime:'video/mp4', suffix:''})''', '', '🔄 Convert to MP4', accept='image/gif,.gif', accept_label='=GIF', kinds='image')

e = E('volume')
tool(e, r'''(o,inp,f) => { const isA=f.type.startsWith('audio/'); const af=o.norm?'loudnorm=I=-16:TP=-1.5:LRA=11':`volume=${o.db}dB`; return isA?{args:['-i',inp,'-af',af,'out.mp3'],out:'out.mp3',mime:'audio/mpeg',suffix:'-volume'}:{args:['-i',inp,'-af',af,'-c:v','copy','-c:a','aac','out.mp4'],out:'out.mp4',mime:'video/mp4',suffix:'-volume'}; }''',
 e.rng('db', 'Volume change', -20, 30, 6, 1, ' dB') + e.chk('norm', 'Normalize loudness instead (EBU R128)'), '🔊 Apply')

e = E('vreverse')
tool(e, r'''(o,inp,f) => { const isA=f.type.startsWith('audio/'); return isA?{args:['-i',inp,'-af','areverse','out.mp3'],out:'out.mp3',mime:'audio/mpeg',suffix:'-reversed'}:{args:['-i',inp,'-vf','reverse','-af','areverse','-c:v','libx264','-preset','veryfast','-crf','23','out.mp4'],out:'out.mp4',mime:'video/mp4',suffix:'-reversed'}; }''',
 '', '⏪ Reverse')

e = E('vframe')
tool(e, r'''(o,inp) => ({args:['-ss',String(o.t||0),'-i',inp,'-frames:v','1','-q:v','2','out.'+o.fmt], out:'out.'+o.fmt, mime:o.fmt==='png'?'image/png':'image/jpeg', suffix:'-frame-'+(o.t||0)+'s'})''',
 row(e.num('t', 'Time (seconds)', 1, 'step="0.1" min="0"'), e.sel('fmt', 'Format', [('jpg', '=JPG'), ('png', '=PNG')])), '📸 Extract frame', accept='video/*', kinds='video')

# ---------------- recorders ----------------
REC = '''<div class="panel center">{opts}<div class="btns" style="justify-content:center"><button class="btn" id="go">⏺ {{{{rec}}}}</button><button class="btn ghost" id="pa" disabled>⏸ {{{{ui.pause}}}}</button></div>
<div class="big-out mono" id="tm">00:00</div>{preview}<div id="out"></div></div>
<script>
(()=>{{ const {{$,download,toast,opts}}=T; let mr=null, chunks=[], t0=0, acc=0, iv, streams=[];
const fmt=s=>String(Math.floor(s/60)).padStart(2,'0')+':'+String(Math.floor(s%60)).padStart(2,'0');
const getStream = {get};
function stopAll(){{ streams.forEach(s=>s.getTracks().forEach(t=>t.stop())); streams=[]; clearInterval(iv); }}
$('#go').onclick=async()=>{{ if(mr&&mr.state!=='inactive'){{ mr.stop(); return; }}
  let s; try{{ s=await getStream(opts()); }}catch(e){{ toast(e.message||UI.not_supported); return; }}
  const types=['video/mp4;codecs=avc1,mp4a','video/webm;codecs=vp9,opus','video/webm','audio/webm;codecs=opus','audio/mp4','audio/webm']; const want='{kind}'; const mt=types.filter(t=>t.startsWith(want)).find(t=>MediaRecorder.isTypeSupported(t))||'';
  mr=new MediaRecorder(s, mt?{{mimeType:mt}}:{{}}); chunks=[]; mr.ondataavailable=e=>e.data.size&&chunks.push(e.data);
  mr.onstop=()=>{{ stopAll(); const b=new Blob(chunks,{{type:mr.mimeType}}); const ext=mr.mimeType.includes('mp4')?(want==='audio'?'m4a':'mp4'):'webm'; const u=URL.createObjectURL(b);
    $('#out').innerHTML=(want==='audio'?`<audio src="${{u}}" controls style="width:100%"></audio>`:`<video src="${{u}}" controls playsinline style="width:100%;max-height:420px;border-radius:12px"></video>`)+'<div class="btns" style="justify-content:center"><button class="btn" id="dl">⬇ '+UI.download+' ('+T.fmtBytes(b.size)+')</button></div>';
    $('#dl').onclick=()=>download(b,'{name}-'+new Date().toISOString().slice(0,19).replace(/[:T]/g,'-')+'.'+ext); $('#go').textContent='⏺ '+L.rec; $('#pa').disabled=true; const pv=document.getElementById('live'); if(pv) pv.srcObject=null; }};
  s.getVideoTracks().forEach(t=>t.onended=()=>mr.state!=='inactive'&&mr.stop()); mr.start(1000); t0=Date.now(); acc=0; iv=setInterval(()=>{{ if(mr.state==='recording') $('#tm').textContent=fmt((acc+Date.now()-t0)/1000); }},250);
  $('#go').textContent='⏹ '+UI.stop; $('#pa').disabled=false; const pv=document.getElementById('live'); if(pv){{ pv.srcObject=s; pv.play(); }} }};
$('#pa').onclick=()=>{{ if(mr.state==='recording'){{ mr.pause(); acc+=Date.now()-t0; $('#pa').textContent='▶ '+UI.start; }} else {{ mr.resume(); t0=Date.now(); $('#pa').textContent='⏸ '+UI.pause; }} }};
}})();
</script>'''

e = E('screenrec'); e.en.update({'rec': 'Start recording', 'mic': 'Include microphone', 'sys': 'Include system / tab audio', 'note': 'Choose a screen, window or tab. Recording stays on your device.'})
e.write(REC.format(opts=e.chk('mic', 'Include microphone') + ' ' + e.chk('sys', 'Include system / tab audio', True) + '<p class="muted small">{{note}}</p>',
 preview='<video id="live" muted playsinline style="width:100%;max-height:300px;border-radius:12px;background:#000"></video>', kind='video', name='screen-recording',
 get=r'''async o => { if(!navigator.mediaDevices?.getDisplayMedia) throw new Error(UI.not_supported); const d=await navigator.mediaDevices.getDisplayMedia({video:{frameRate:30},audio:o.sys}); streams.push(d);
  if(!o.mic) return d; const m=await navigator.mediaDevices.getUserMedia({audio:true}); streams.push(m); const ac=new AudioContext(), dst=ac.createMediaStreamDestination();
  [d,m].forEach(s=>{ if(s.getAudioTracks().length) ac.createMediaStreamSource(s).connect(dst); }); return new MediaStream([...d.getVideoTracks(),...dst.stream.getAudioTracks()]); }'''), howto='gen')

e = E('voicerec'); e.en.update({'rec': 'Start recording', 'ec': 'Noise suppression & echo cancellation'})
e.write(REC.format(opts=e.chk('ec', 'Noise suppression & echo cancellation', True), preview='<canvas id="cv" width="800" height="100" style="width:100%;border-radius:10px;background:var(--bg)"></canvas>', kind='audio', name='voice',
 get=r'''async o => { const s=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:o.ec,noiseSuppression:o.ec}}); streams.push(s); const ac=new AudioContext(), an=ac.createAnalyser(); ac.createMediaStreamSource(s).connect(an); const d=new Uint8Array(an.fftSize), x=document.getElementById('cv').getContext('2d');
  (function dr(){ if(!streams.length) return; an.getByteTimeDomainData(d); x.clearRect(0,0,800,100); x.beginPath(); d.forEach((v,i)=>{ const X=i/d.length*800, Y=50+(v-128)/128*45; i?x.lineTo(X,Y):x.moveTo(X,Y); }); x.strokeStyle='#5f7fff'; x.lineWidth=2; x.stroke(); requestAnimationFrame(dr); })(); return s; }'''), howto='gen')

e = E('camrec'); e.en.update({'rec': 'Start recording', 'mic': 'Record audio'})
e.write(REC.format(opts=e.chk('mic', 'Record audio', True), preview='<video id="live" muted playsinline style="width:100%;max-height:360px;border-radius:12px;background:#000;transform:scaleX(-1)"></video>', kind='video', name='webcam',
 get=r'''async o => { const s=await navigator.mediaDevices.getUserMedia({video:{width:{ideal:1280},height:{ideal:720}},audio:o.mic}); streams.push(s); return s; }'''), howto='gen')

# ---------------- generators ----------------
e = E('tone'); e.en.update({'freq': 'Frequency', 'wave': 'Waveform', 'vol': 'Volume', 'play': 'Play', 'note': 'Lower your volume first — high frequencies can be unpleasant.'})
e.write('''<div class="panel center"><div class="big-out mono" id="f">440 Hz</div><input type="range" id="fr" min="0" max="1000" value="''' + str(int(1000 * (0.4))) + '''" style="max-width:600px"><div class="row" style="max-width:600px;margin:10px auto"><div class="field"><label>{{freq}} (Hz)</label><input type="number" id="fn" value="440" min="1" max="22000"></div>
<div class="field"><label>{{wave}}</label><select id="w"><option value="sine">Sine</option><option value="square">Square</option><option value="sawtooth">Sawtooth</option><option value="triangle">Triangle</option></select></div><div class="field"><label>{{vol}}</label><input type="range" id="v" min="0" max="100" value="30"></div></div>
<div class="btns" style="justify-content:center"><button class="btn" id="go">▶ {{play}}</button></div><p class="muted small">{{note}}</p></div>
<script>
(()=>{ const {$}=T; let ac, osc, g; const toF=p=>Math.round(20*Math.pow(1000,p/1000)), toP=f=>Math.log(f/20)/Math.log(1000)*1000;
const upd=f=>{ $('#f').textContent=f+' Hz'; if(osc) osc.frequency.setTargetAtTime(f,ac.currentTime,0.02); }; $('#fr').value=toP(440);
$('#fr').oninput=()=>{ const f=toF(+$('#fr').value); $('#fn').value=f; upd(f); }; $('#fn').oninput=()=>{ const f=+$('#fn').value; $('#fr').value=toP(f); upd(f); };
$('#w').oninput=()=>osc&&(osc.type=$('#w').value); $('#v').oninput=()=>g&&g.gain.setTargetAtTime(($('#v').value/100)**2,ac.currentTime,0.02);
$('#go').onclick=()=>{ if(osc){ osc.stop(); osc=null; $('#go').textContent='▶ '+L.play; return; } ac=ac||new AudioContext(); osc=ac.createOscillator(); g=ac.createGain(); osc.type=$('#w').value; osc.frequency.value=+$('#fn').value; g.gain.value=($('#v').value/100)**2; osc.connect(g).connect(ac.destination); osc.start(); $('#go').textContent='⏹ '+UI.stop; }; })();
</script>''', howto='gen')

e = E('metronome'); e.en.update({'bpm': 'BPM', 'beats': 'Beats per bar', 'tap': 'Tap tempo'})
e.write('''<div class="panel center"><div class="big-out mono" id="b">120</div><input type="range" id="r" min="30" max="260" value="120" style="max-width:600px"><div class="row" style="max-width:420px;margin:10px auto"><div class="field"><label>{{beats}}</label><select id="n"><option>2</option><option>3</option><option selected>4</option><option>5</option><option>6</option><option>7</option></select></div></div>
<div id="dots" style="display:flex;gap:10px;justify-content:center;margin:10px 0"></div><div class="btns" style="justify-content:center"><button class="btn" id="go">▶ {{ui.start}}</button><button class="btn ghost" id="tap">👆 {{tap}}</button></div></div>
<script>
(()=>{ const {$}=T; let ac, next=0, beat=0, timer=null, taps=[]; const bpm=()=>+$('#r').value;
const dots=()=>{ $('#dots').innerHTML=Array.from({length:+$('#n').value},(_,i)=>`<span style="width:22px;height:22px;border-radius:50%;background:var(--surface-2);display:inline-block" data-i="${i}"></span>`).join(''); }; dots();
function click(t,acc){ const o=ac.createOscillator(), g=ac.createGain(); o.frequency.value=acc?1500:1000; g.gain.setValueAtTime(0.5,t); g.gain.exponentialRampToValueAtTime(0.001,t+0.05); o.connect(g).connect(ac.destination); o.start(t); o.stop(t+0.06); }
function sched(){ while(next<ac.currentTime+0.1){ const n=+$('#n').value, b=beat%n; click(next,b===0); const d=b; setTimeout(()=>document.querySelectorAll('#dots span').forEach((s,i)=>s.style.background=i===d?(d===0?'var(--accent)':'#40dca5'):'var(--surface-2)'),Math.max(0,(next-ac.currentTime)*1000)); next+=60/bpm(); beat++; } }
$('#go').onclick=()=>{ if(timer){ clearInterval(timer); timer=null; $('#go').textContent='▶ '+UI.start; return; } ac=ac||new AudioContext(); next=ac.currentTime+0.05; beat=0; timer=setInterval(sched,25); $('#go').textContent='⏹ '+UI.stop; };
$('#r').oninput=()=>$('#b').textContent=bpm(); $('#n').onchange=dots;
$('#tap').onclick=()=>{ const t=performance.now(); taps=taps.filter(x=>t-x<3000); taps.push(t); if(taps.length>1){ const avg=(taps[taps.length-1]-taps[0])/(taps.length-1); const b=Math.round(60000/avg); if(b>=30&&b<=260){ $('#r').value=b; $('#b').textContent=b; } } }; })();
</script>''', howto='gen')

e = E('noise'); e.en.update({'white': 'White noise', 'pink': 'Pink noise', 'brown': 'Brown noise', 'vol': 'Volume', 'timer': 'Stop after (minutes, 0 = never)'})
e.write('''<div class="panel center"><div class="seg" id="t" style="justify-content:center"><button class="active" data-v="white">{{white}}</button><button data-v="pink">{{pink}}</button><button data-v="brown">{{brown}}</button></div>
<div class="row" style="max-width:480px;margin:0 auto"><div class="field"><label>{{vol}}</label><input type="range" id="v" min="0" max="100" value="40"></div><div class="field"><label>{{timer}}</label><input type="number" id="tm" value="0" min="0"></div></div>
<div class="btns" style="justify-content:center"><button class="btn" id="go" style="font-size:18px">▶ {{ui.start}}</button></div></div>
<script>
(()=>{ const {$,$$}=T; let ac, src, g, kind='white', st;
function buf(){ const len=ac.sampleRate*4, b=ac.createBuffer(2,len,ac.sampleRate); for(let c=0;c<2;c++){ const d=b.getChannelData(c); let b0=0,b1=0,b2=0,b3=0,b4=0,b5=0,b6=0,last=0;
  for(let i=0;i<len;i++){ const w=Math.random()*2-1; if(kind==='white') d[i]=w*0.5; else if(kind==='pink'){ b0=0.99886*b0+w*0.0555179; b1=0.99332*b1+w*0.0750759; b2=0.969*b2+w*0.153852; b3=0.8665*b3+w*0.3104856; b4=0.55*b4+w*0.5329522; b5=-0.7616*b5-w*0.016898; d[i]=(b0+b1+b2+b3+b4+b5+b6+w*0.5362)*0.11; b6=w*0.115926; } else { last=(last+0.02*w)/1.02; d[i]=last*3.5; } } } return b; }
function start(){ ac=ac||new AudioContext(); stop(); src=ac.createBufferSource(); src.buffer=buf(); src.loop=true; g=ac.createGain(); g.gain.value=($('#v').value/100)**2; src.connect(g).connect(ac.destination); src.start(); $('#go').textContent='⏹ '+UI.stop; const m=+$('#tm').value; clearTimeout(st); if(m>0) st=setTimeout(stop,m*60000); }
function stop(){ if(src){ src.stop(); src=null; } $('#go').textContent='▶ '+UI.start; }
$('#go').onclick=()=>src?stop():start(); $('#v').oninput=()=>g&&(g.gain.value=($('#v').value/100)**2); $$('#t button').forEach(b=>b.onclick=()=>{ $$('#t button').forEach(x=>x.classList.remove('active')); b.classList.add('active'); kind=b.dataset.v; if(src) start(); }); })();
</script>''', howto='gen')

e = E('bpmtap'); e.en.update({'tap': 'Tap here (or press any key) to the beat', 'avg': 'Average BPM', 'taps': 'Taps'})
e.write('''<div class="panel center"><button class="btn" id="tap" style="width:100%;height:200px;font-size:22px">👆 {{tap}}</button><div class="big-out mono" id="b">—</div><p class="muted" id="n"></p><button class="btn ghost" id="r">↺ {{ui.reset}}</button></div>
<script>(()=>{ const {$}=T; let t=[]; const tap=()=>{ const n=performance.now(); if(t.length&&n-t[t.length-1]>2500) t=[]; t.push(n); if(t.length>1) $('#b').textContent=Math.round(60000*(t.length-1)/(t[t.length-1]-t[0])); $('#n').textContent=L.taps+': '+t.length; };
$('#tap').onclick=tap; document.addEventListener('keydown',e=>{ if(!e.repeat){ e.preventDefault(); tap(); } }); $('#r').onclick=()=>{ t=[]; $('#b').textContent='—'; $('#n').textContent=''; }; })();</script>''', howto='gen')
print('media ok')

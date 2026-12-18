import { SignalForgeAPI } from './services/api.js';
window.SignalForgeAPI = SignalForgeAPI;
const root=document.getElementById('root');
try{
 const [models,response]=await Promise.all([SignalForgeAPI.bootstrap(),fetch('/api/play/overview',{cache:'no-store'})]);
 if(!response.ok)throw new Error('Showcase API HTTP '+response.status);
 window.SIGNALFORGE_MODELS=models;
 window.SIGNALFORGE_SHOWCASE=await response.json();
 const script=document.createElement('script');script.src='/src/app.js';script.onerror=()=>root.textContent='React program failed to load';document.body.appendChild(script);
}catch(err){root.innerHTML='<div style="padding:40px;max-width:650px;margin:6vh auto;background:#1d2c4c;color:#fff;border-radius:20px;font:16px system-ui"><h2>⚡ Server connection needed</h2><p>Double-click START_WINDOWS.bat from the extracted project folder. Open http://127.0.0.1:4280 once the server is running.</p><pre id="error" style="white-space:pre-wrap"></pre></div>';root.querySelector('#error').textContent=String(err.message||err);}

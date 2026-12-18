/*
 * SignalForge PRO 7.1 — Professional Interactive Experience
 * React 16.0 (class components, no hooks, no Fragment)
 * Bloomberg-style UI · Female Presenter Intro · Human vs Machine Simulation
 * Technical Evaluation Dashboard · AI Research Assistant
 */
(function () {
'use strict';

var R = window.React;
var h = R.createElement;

/* ─── API helpers ─────────────────────────────────────────────────── */
var API = function(path, opts) {
  return fetch(path, Object.assign({cache:'no-store'}, opts||{}))
    .then(function(r){
      return r.json().catch(function(){return{};}).then(function(d){
        if(!r.ok) throw new Error(d.detail||d.error||('HTTP '+r.status));
        return d;
      });
    });
};
var post = function(path, body){
  return API(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
};

/* ─── SVG Icons (Lucide-style, inline) ───────────────────────────── */
var ICONS = {
  signal: '<path stroke-linecap="round" stroke-linejoin="round" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"/>',
  play: '<polygon points="5 3 19 12 5 21 5 3"/>',
  pause: '<rect x="6" y="4" width="4" height="16"/><rect x="14" y="4" width="4" height="16"/>',
  stop: '<rect x="3" y="3" width="18" height="18" rx="2"/>',
  volume: '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14M15.54 8.46a5 5 0 0 1 0 7.07"/>',
  mute: '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><line x1="23" y1="9" x2="17" y2="15"/><line x1="17" y1="9" x2="23" y2="15"/>',
  skip: '<polygon points="5 4 15 12 5 20 5 4"/><line x1="19" y1="5" x2="19" y2="19"/>',
  refresh: '<polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/>',
  arrowRight: '<line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/>',
  arrowLeft: '<line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/>',
  trendUp: '<polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/>',
  trendDown: '<polyline points="23 18 13.5 8.5 8.5 13.5 1 6"/><polyline points="17 18 23 18 23 12"/>',
  minus: '<line x1="5" y1="12" x2="19" y2="12"/>',
  check: '<polyline points="20 6 9 17 4 12"/>',
  x: '<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>',
  info: '<circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/>',
  cpu: '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/><line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/><line x1="20" y1="9" x2="23" y2="9"/><line x1="20" y1="14" x2="23" y2="14"/><line x1="1" y1="9" x2="4" y2="9"/><line x1="1" y1="14" x2="4" y2="14"/>',
  database: '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/>',
  layers: '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>',
  barChart: '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/>',
  settings: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>',
  mic: '<path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/><line x1="8" y1="23" x2="16" y2="23"/>',
  maximize: '<path d="M8 3H5a2 2 0 0 0-2 2v3m18 0V5a2 2 0 0 0-2-2h-3m0 18h3a2 2 0 0 0 2-2v-3M3 16v3a2 2 0 0 0 2 2h3"/>',
  grid: '<rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/>',
  search: '<circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>',
  user: '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
  award: '<circle cx="12" cy="8" r="6"/><path d="M15.477 12.89L17 22l-5-3-5 3 1.523-9.11"/>',
  target: '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
  home: '<path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/>',
  presentation: '<path d="M2 3h20"/><path d="M21 3v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V3"/><path d="M7 21l5-5 5 5"/>',
  reset: '<path d="M2.5 2v6h6"/><path d="M2.66 15.57a10 10 0 1 0 .57-8.38"/>',
};

function icon(name, size, cls) {
  size = size || 16;
  cls = cls || '';
  var paths = ICONS[name] || '';
  return h('svg', {
    className: 'sf-icon ' + cls,
    width: size, height: size,
    viewBox: '0 0 24 24',
    fill: 'none',
    stroke: 'currentColor',
    strokeWidth: 1.8,
    strokeLinecap: 'round',
    strokeLinejoin: 'round',
    dangerouslySetInnerHTML: {__html: paths}
  });
}

/* ─── Speech Controller ───────────────────────────────────────────── */
var Speech = {
  _q: [], _busy: false, _muted: false, _sub: null, _speed: 0.80,
  setMuted: function(v){ this._muted=v; if(v && window.speechSynthesis) window.speechSynthesis.cancel(); },
  setSub: function(fn){ this._sub=fn; },
  setLipCb: function(fn){ /* no-op — lip sync removed */ },
  say: function(text, done){
    if(!text) return;
    this._q.push({text:text, done:done});
    if(!this._busy) this._next();
  },
  _next: function(){
    var self=this;
    if(!this._q.length){ this._busy=false; if(this._sub) this._sub(''); return; }
    var item=this._q.shift();
    this._busy=true;
    if(this._sub) this._sub(item.text);
    if(this._muted || !window.speechSynthesis){
      setTimeout(function(){ if(item.done) item.done(); self._next(); }, 60);
      return;
    }
    var utt=new SpeechSynthesisUtterance(item.text);
    utt.rate=this._speed; utt.pitch=1.0; utt.volume=1;
    var voices=window.speechSynthesis.getVoices();
    var pick=null;
    var prefs=['Samantha','Zira','Google UK English Female','Karen','Moira','Tessa','Fiona','Nicky','Google US English'];
    for(var pi=0; pi<prefs.length && !pick; pi++){
      for(var vi=0; vi<voices.length; vi++){
        if(voices[vi].name.toLowerCase().indexOf(prefs[pi].toLowerCase())>=0){ pick=voices[vi]; break; }
      }
    }
    if(!pick){ for(var vi2=0;vi2<voices.length;vi2++){ if(/en/i.test(voices[vi2].lang)){ pick=voices[vi2]; break; } } }
    if(pick) utt.voice=pick;
    utt.onend=function(){ if(item.done) item.done(); self._next(); };
    utt.onerror=function(){ if(item.done) item.done(); self._next(); };
    window.speechSynthesis.speak(utt);
  },
  stop: function(){
    this._q=[];this._busy=false;
    if(window.speechSynthesis) window.speechSynthesis.cancel();
    if(this._sub) this._sub('');
  }
};

/* ─── Narration scripts — 3 lengths ──────────────────────────────── */
var NARRATIONS = {
  short: {
    label: '30 sec',
    segments: [
      "Welcome to SignalForge PRO — an AI-powered financial analytics and machine learning research platform.",
      "Our system trains machine learning models on real historical earnings events, then lets you challenge those predictions with your own intuition.",
      "Explore the interactive simulation, compare human versus machine accuracy, and examine the actual research metrics behind the system.",
      "Let us begin."
    ]
  },
  medium: {
    label: '1 min',
    segments: [
      "Welcome to SignalForge PRO, an intelligent financial analytics and machine learning research platform.",
      "Financial markets generate enormous amounts of information every day. However, transforming this information into meaningful insights remains a significant challenge.",
      "Our project explores how machine learning can analyse financial indicators, identify underlying patterns and support data-driven decision-making.",
      "SignalForge combines financial data processing, predictive modelling, interactive visualisation and artificial intelligence within a unified platform.",
      "Through our interactive simulation, you can analyse real historical financial events, make independent predictions and compare your decisions with our machine learning system.",
      "SignalForge demonstrates both the capabilities and limitations of artificial intelligence in financial decision-making.",
      "Let us now explore the intelligence behind SignalForge."
    ]
  },
  long: {
    label: '1.5 min',
    segments: [
      "Welcome to SignalForge PRO, an intelligent financial analytics and machine learning research platform.",
      "Financial markets generate enormous amounts of information every day. However, transforming this information into meaningful insights remains a significant challenge.",
      "Our project explores how machine learning can analyse financial indicators, identify underlying patterns and support data-driven decision-making.",
      "SignalForge combines financial data processing, predictive modelling, interactive visualisation and artificial intelligence within a unified platform.",
      "Rather than simply displaying predictions, our system helps users understand how machine learning models arrive at their conclusions, where predictions may fail, and how human judgement compares with computational intelligence.",
      "Through our interactive simulation, you can analyse real historical financial events, make independent predictions and compare your decisions with our machine learning system.",
      "You can also explore model performance, financial indicators and technical insights through our integrated AI research assistant.",
      "SignalForge is a research and educational platform that demonstrates both the capabilities and limitations of artificial intelligence in financial decision-making.",
      "Let us now explore the intelligence behind SignalForge."
    ]
  }
};

/* ─── Real metrics from actual trained models ─────────────────────── */
var REAL_METRICS = {
  regression: {
    'Mean Baseline':      { val_mae: 2.86, test_mae: 3.48, test_rmse: 5.31, dir_acc: 36.8, selected: true },
    'Ridge Regression':   { val_mae: 3.69, test_mae: 3.82, test_rmse: 5.52, dir_acc: 60.5, selected: false },
    'Random Forest':      { val_mae: 3.81, test_mae: 3.59, test_rmse: 5.53, dir_acc: 57.9, selected: false },
    'Gradient Boosting':  { val_mae: 3.73, test_mae: 4.02, test_rmse: 5.88, dir_acc: 44.7, selected: false }
  },
  classification: {
    'Logistic Regression':       { test_acc: 44.7, macro_f1: 34.6, n_test: 38 },
    'Random Forest Classifier':  { test_acc: 50.0, macro_f1: 36.5, n_test: 38 }
  },
  splits: { train: 107, val: 19, test: 38 }
};

/* ═══════════════════════════════════════════════════════════════════
   INTRO SCREEN
   ═══════════════════════════════════════════════════════════════════ */
var IntroScreen = (function(_s){
  function IntroScreen(p){
    _s.call(this,p);
    this.state={
      playing:false, narIdx:0, muted:false, vol:0.8,
      subtitle:'', done:false,
      selectedLength:'medium'  // 'short' | 'medium' | 'long'
    };
    this._vid=null;
  }
  IntroScreen.prototype=Object.create(_s.prototype);
  IntroScreen.prototype.constructor=IntroScreen;

  IntroScreen.prototype.componentDidMount=function(){
    var self=this;
    Speech.setSub(function(t){ self.setState({subtitle:t}); });
    if(window.speechSynthesis){
      window.speechSynthesis.onvoiceschanged=function(){};
      window.speechSynthesis.getVoices();
    }
  };
  IntroScreen.prototype.componentWillUnmount=function(){
    Speech.stop(); Speech.setSub(null);
    if(this._vid){ this._vid.pause(); }
  };

  IntroScreen.prototype._start=function(){
    var self=this;
    if(this._vid){
      this._vid.muted=true;
      this._vid.currentTime=0;
      this._vid.play().catch(function(){});
    }
    this.setState({playing:true, narIdx:0, done:false});
    this._speakNext(0);
  };

  IntroScreen.prototype._speakNext=function(idx){
    var self=this;
    var segs=NARRATIONS[this.state.selectedLength].segments;
    if(idx>=segs.length){ this.setState({done:true}); return; }
    this.setState({narIdx:idx});
    Speech.say(segs[idx], function(){ self._speakNext(idx+1); });
  };

  IntroScreen.prototype._stop=function(){
    Speech.stop();
    if(this._vid){ this._vid.pause(); this._vid.currentTime=0; }
    this.setState({playing:false, done:false, narIdx:0, subtitle:''});
  };

  IntroScreen.prototype._skip=function(){
    Speech.stop();
    if(this._vid) this._vid.pause();
    if(this.props.onDone) this.props.onDone();
  };

  IntroScreen.prototype.render=function(){
    var self=this; var s=this.state;
    var segs=NARRATIONS[s.selectedLength].segments;
    var lengthKeys=Object.keys(NARRATIONS);

    return h('div',{className:'intro-screen'},
      h('div',{className:'intro-bg-grid'}),
      h('div',{className:'intro-bg-line'}),
      h('div',{className:'sf-subtitle-bar '+(s.subtitle?'':'hidden')},s.subtitle),

      h('div',{className:'intro-v2-layout'},

        /* ── LEFT: Info panel ── */
        h('div',{className:'intro-v2-left'},

          h('div',{className:'intro-logo'},
            h('div',{className:'intro-logo-mark'}, icon('signal',18,'sf-cyan')),
            h('div',{className:'intro-logo-text'},
              h('strong',null,'SIGNALFORGE PRO'),
              'VERSION 7.1 — RESEARCH TERMINAL'
            )
          ),

          h('h1',{className:'intro-heading'},
            'AI-Powered Financial ',
            h('span',null,'Intelligence Platform')
          ),

          h('p',{className:'intro-subheading'},
            'An integrated machine learning research platform combining financial data processing, predictive modelling and interactive visualisation.'
          ),

          h('div',{className:'intro-stats'},
            h('div',{className:'intro-stat'}, h('strong',null,'107'), h('span',null,'Training Events')),
            h('div',{className:'intro-stat'}, h('strong',null,'38'),  h('span',null,'Test Events')),
            h('div',{className:'intro-stat'}, h('strong',null,'48'),  h('span',null,'Companies')),
            h('div',{className:'intro-stat'}, h('strong',null,'4'),   h('span',null,'ML Models'))
          ),

          /* Length selector */
          h('div',{className:'intro-v2-section-label'},'Introduction Length'),
          h('div',{className:'intro-length-row'},
            lengthKeys.map(function(key){
              return h('button',{
                key:key,
                className:'sf-btn sf-btn-sm '+(s.selectedLength===key?'sf-btn-active':''),
                disabled:s.playing,
                onClick:function(){ self.setState({selectedLength:key}); }
              }, NARRATIONS[key].label);
            })
          ),

          /* Control buttons */
          h('div',{className:'intro-v2-controls'},
            !s.playing
              ? h('button',{className:'sf-btn sf-btn-primary',style:{width:'100%'},onClick:function(){ self._start(); }},
                  icon('play',14),' Start Introduction')
              : s.done
                ? h('button',{className:'sf-btn sf-btn-primary',style:{width:'100%'},onClick:function(){ if(self.props.onDone) self.props.onDone(); }},
                    icon('arrowRight',14),' Enter Platform')
                : h('button',{className:'sf-btn sf-btn-primary',style:{width:'100%',opacity:0.7},disabled:true},
                    h('span',{className:'sf-spin'}), ' Presenting...'),

            s.playing && !s.done && h('button',{className:'sf-btn',style:{width:'100%'},onClick:function(){ self._stop(); }},
              icon('stop',14),' Stop'),

            h('div',{className:'intro-v2-row'},
              h('button',{className:'sf-btn',style:{flex:1},onClick:function(){ self._skip(); }},
                icon('skip',13),' Skip'),
              h('button',{className:'sf-btn sf-btn-ghost',onClick:function(){ var m=!s.muted; self.setState({muted:m}); Speech.setMuted(m); }},
                s.muted ? icon('mute',14) : icon('volume',14))
            )
          ),

          /* Volume */
          h('div',{className:'intro-vol-row'},
            icon('volume',12,'sf-dim'),
            h('input',{type:'range',min:0,max:1,step:0.05,value:s.vol,
              style:{flex:1,accentColor:'var(--sf-cyan)'},
              onChange:function(e){ var v=parseFloat(e.target.value); self.setState({vol:v}); Speech.setMuted(v===0); }}),
            h('span',{style:{fontSize:'10px',color:'var(--sf-text3)',minWidth:'32px',textAlign:'right'}},Math.round(s.vol*100)+'%')
          )
        ),

        /* ── RIGHT: Presenter video (square / contained) ── */
        h('div',{className:'intro-v2-right'},
          h('div',{className:'intro-v2-video-frame'},
            h('video',{
              ref:function(el){ self._vid=el; },
              src:'/public/videos/presenter.mp4',
              playsInline:true,
              loop:true,
              muted:true,
              preload:'auto',
              className:'intro-v2-video'
            }),
            /* Speaking indicator — simple, no overlay on face */
            s.playing && !s.done && h('div',{className:'intro-v2-speaking'},
              h('span',{className:'intro-speaking-dot'},' Speaking')
            )
          ),

          /* Progress dots */
          h('div',{className:'intro-dots-row'},
            segs.map(function(_,i){
              return h('div',{key:i, className:'intro-dot '+(i<s.narIdx?'done':i===s.narIdx&&s.playing?'active':'')});
            }),
            h('span',{className:'intro-dot-label'},
              s.playing&&!s.done
                ? (s.narIdx+1)+' / '+segs.length
                : s.done ? 'Complete' : NARRATIONS[s.selectedLength].label)
          ),

          h('div',{className:'intro-v2-name'},
            h('span',null,'AI Research Presenter'),
            h('span',{style:{color:'var(--sf-text3)', fontSize:'10px'}},'SignalForge PRO Introduction')
          )
        )
      )
    );
  };
  return IntroScreen;
}(R.Component));

/* ═══════════════════════════════════════════════════════════════════
   MODE SELECTOR
   ═══════════════════════════════════════════════════════════════════ */
function ModeSelector(props){
  var modes=[
    {
      id:'student', iconName:'layers',
      title:'Learning Experience',
      desc:'Interactive guided simulation with the Human vs Machine Intelligence experiment. Analyse real historical financial events and compare your predictions with our trained models.',
      tags:['Interactive Simulation','Guided Walkthrough','Performance Analytics','AI Assistant']
    },
    {
      id:'judge', iconName:'cpu',
      title:'Technical Evaluation',
      desc:'Comprehensive evaluation dashboard for research assessment. Covers methodology, model architecture, evaluation metrics, chronological validation and experimental results.',
      tags:['ML Architecture','Model Metrics','Research Evidence','Validation Strategy']
    }
  ];
  return h('div',{className:'mode-screen'},
    h('div',{className:'mode-container'},
      h('div',{className:'mode-header'},
        h('p',{className:'sf-eyebrow',style:{marginBottom:'10px'}},'SIGNALFORGE PRO 7.1'),
        h('h1',{className:'sf-h1'},'Select Experience Mode'),
        h('p',null,'Choose the appropriate interface for your session')
      ),
      h('div',{className:'mode-grid'},
        modes.map(function(m){
          return h('button',{key:m.id, className:'mode-card', onClick:function(){ props.onSelect(m.id); }},
            h('div',{className:'mode-card-icon'}, icon(m.iconName,18,'sf-cyan')),
            h('h2',null,m.title),
            h('p',null,m.desc),
            h('div',{className:'mode-card-tags'},
              m.tags.map(function(t){ return h('span',{key:t,className:'mode-tag'},t); })
            )
          );
        })
      ),
      h('p',{className:'mode-footer'},'Session mode can be changed at any time from the navigation bar'),
      h('p',{className:'mode-footer',style:{marginTop:'10px'}},
        h('button',{className:'sf-btn sf-btn-sm sf-btn-ghost',onClick:function(){ props.onIntro&&props.onIntro(); }},icon('arrowLeft',12),' Back to Introduction')
      )
    )
  );
}

/* ═══════════════════════════════════════════════════════════════════
   ARCHITECTURE WALKTHROUGH
   ═══════════════════════════════════════════════════════════════════ */
var ARCH_STAGES = [
  {
    id:'data', name:'Financial Data',
    detail:'<b>Source:</b> Historical daily OHLCV data for 19 NSE-listed companies (Yahoo Finance, downloaded via executed Colab notebook). Quarterly financial statements for 48 companies from Screener.in public records.<br><br><b>Coverage:</b> 16,091 daily price bars (2023–2026). 48 sourced quarterly financial records covering revenue, PAT, EPS and operating margin.<br><br><b>Integrity:</b> No synthetic candles. No fabricated financials. All prices are historical archive snapshots, not live feeds.'
  },
  {
    id:'preprocess', name:'Preprocessing',
    detail:'<b>OHLCV processing:</b> NaN removal, volume validation, positive-price enforcement. SMA-20, SMA-50 and RSI-14 computed server-side across full history.<br><br><b>Financial processing:</b> Year-over-year growth calculations (same quarter, prior year). QoQ comparisons. Operating margin computation.<br><br><b>Event windows:</b> 233 earnings announcement windows extracted. Pre-release features captured at Te-1 close. Reaction-day prices excluded from all model inputs to prevent leakage.'
  },
  {
    id:'features', name:'Feature Engineering',
    detail:'<b>8 input features per event:</b> (1) Revenue growth YoY, (2) PAT growth YoY, (3) Operating margin, (4) EPS momentum, (5) Pre-announcement price return, (6) Relative volume, (7) Silent days prior to announcement, (8) Sector-adjusted prior growth.<br><br><b>Target variable:</b> Reaction-day close-to-close return (%). This is a regression target for continuous prediction and a 3-class label (Up / Flat / Down) for classification.'
  },
  {
    id:'models', name:'ML Models',
    detail:'<b>Regression:</b> Mean baseline (validation-selected model), Ridge Regression, Random Forest Regressor, Gradient Boosting Regressor. Trained per market-cap category (Large / Mid / Small / Micro Cap) to account for distributional differences.<br><br><b>Classification:</b> Logistic Regression (3-class), Random Forest Classifier (3-class). Direction: Up (>+1.5%), Down (<-1.5%), Flat.<br><br><b>Experimental:</b> Temporal Transformer for revenue growth forecasting (separate task, not deployed for event predictions).'
  },
  {
    id:'eval', name:'Model Evaluation',
    detail:'<b>Chronological split:</b> Train 107 events / Validation 19 events / Test 38 events. No shuffling. Models never see future events during training.<br><br><b>Selection:</b> Model selected on validation MAE before test evaluation. The Mean Baseline achieved lowest validation MAE (2.86 pp), outperforming Ridge (3.69 pp) and Random Forest (3.81 pp).<br><br><b>Test results:</b> Mean Baseline test MAE 3.48 pp. Random Forest direction accuracy 57.9% on 38 test events.'
  },
  {
    id:'predict', name:'Prediction Engine',
    detail:'<b>Inference:</b> Exported model coefficients (Ridge, Random Forest trees, Gradient Boosting) stored as JSON. No live Scikit-learn inference — all predictions computed from exported parameters.<br><br><b>Scenario Studio:</b> Sliders modify the 8 input features. Inference re-runs against exported model coefficients in real time.<br><br><b>Limitations:</b> Small category samples (avg. 6 holdout cases per cap). No causal claims — features are associational only.'
  },
  {
    id:'dashboard', name:'Interactive Dashboard',
    detail:'<b>Frontend:</b> React 16.0 (vanilla, no build step). All components are class-based for React 16.0 compatibility.<br><br><b>Backend:</b> Python 3.11+, FastAPI, Uvicorn. SQLite for all data persistence.<br><br><b>AI Assistant:</b> Optional local Ollama (llama3:latest preferred). Fully offline fallback with deterministic answers.<br><br><b>Deployment:</b> Single-process, fully offline. No cloud APIs, no CDN, no npm. Runs on Windows via START_WINDOWS.bat.'
  }
];

var WalkthroughScreen = (function(_s){
  function WalkthroughScreen(p){ _s.call(this,p); this.state={active:0}; }
  WalkthroughScreen.prototype=Object.create(_s.prototype);
  WalkthroughScreen.prototype.constructor=WalkthroughScreen;
  WalkthroughScreen.prototype.render=function(){
    var self=this; var s=this.state;
    var active=ARCH_STAGES[s.active];
    return h('div',{className:'sf-content'},
      h('div',{className:'walk-screen'},
        h('div',{className:'walk-header'},
          h('p',{className:'sf-eyebrow',style:{marginBottom:'8px'}},'SYSTEM ARCHITECTURE'),
          h('h1',{className:'sf-h1',style:{marginBottom:'8px'}},'How SignalForge Works'),
          h('p',{className:'sf-muted',style:{fontSize:'12px'}},'Select any stage to explore the technical implementation details.')
        ),
        // Pipeline row
        h('div',{className:'arch-pipeline'},
          ARCH_STAGES.map(function(stage,i){
            return [
              i>0 ? h('div',{key:'sep'+i,className:'arch-arrow'}, icon('arrowRight',14,'sf-dim')) : null,
              h('div',{
                key:stage.id,
                className:'arch-stage '+(s.active===i?'active':''),
                onClick:function(){ self.setState({active:i}); Speech.stop(); Speech.say(stage.name+'. '+stage.detail.replace(/<[^>]+>/g,'').slice(0,120)+'...'); }
              },
                h('span',{className:'arch-stage-num'}, String(i+1).padStart(2,'0')),
                h('div',{className:'arch-stage-icon'}, icon(['database','settings','layers','cpu','barChart','target','grid'][i]||'info',24,'sf-cyan')),
                h('span',{className:'arch-stage-name'}, stage.name)
              )
            ];
          })
        ),
        // Detail panel
        h('div',{className:'arch-detail'},
          h('h3',null, active.name),
          h('p',{dangerouslySetInnerHTML:{__html: active.detail}})
        ),
        h('div',{className:'sf-flex sf-gap-sm',style:{justifyContent:'space-between'}},
          h('button',{className:'sf-btn',disabled:s.active===0,onClick:function(){ self.setState({active:s.active-1}); }}, icon('arrowLeft',14),' Previous'),
          s.active<ARCH_STAGES.length-1
            ? h('button',{className:'sf-btn sf-btn-primary',onClick:function(){ self.setState({active:s.active+1}); }}, 'Next Stage ',icon('arrowRight',14))
            : h('button',{className:'sf-btn sf-btn-primary',onClick:function(){ if(self.props.onDone) self.props.onDone(); }}, 'Begin Simulation ',icon('arrowRight',14))
        )
      )
    );
  };
  return WalkthroughScreen;
}(R.Component));

/* ═══════════════════════════════════════════════════════════════════
   STAGE BAR
   ═══════════════════════════════════════════════════════════════════ */
function StageBar(props){
  var stages=['Company','Event','Prediction','AI Analysis','Outcome'];
  var cur=props.stage;
  var items=[];
  for(var i=0;i<stages.length;i++){
    if(i>0) items.push(h('div',{key:'s'+i,className:'sf-stage-sep '+(i<=cur?'done':'')}));
    items.push(h('div',{key:'n'+i,className:'sf-stage-item'},
      h('div',{className:'sf-stage-num '+(i<cur?'done':i===cur?'active':'')}, i<cur?icon('check',10):String(i+1)),
      h('span',{className:'sf-stage-label '+(i===cur?'active':'')}, stages[i])
    ));
  }
  return h('div',{className:'sf-stages'}, items);
}

/* ═══════════════════════════════════════════════════════════════════
   COMPANY PICKER
   ═══════════════════════════════════════════════════════════════════ */
var CompanyPicker=(function(_s){
  function CompanyPicker(p){ _s.call(this,p); this.state={q:''}; }
  CompanyPicker.prototype=Object.create(_s.prototype);
  CompanyPicker.prototype.constructor=CompanyPicker;
  CompanyPicker.prototype.render=function(){
    var self=this; var q=this.state.q;
    var list=this.props.roster.filter(function(c){
      return (c.name+' '+c.symbol+' '+(c.sector||'')).toLowerCase().indexOf(q.toLowerCase())>=0;
    });
    return h('div',{className:'sf-content'},
      h('div',{className:'sf-p-sm sf-flex-between',style:{borderBottom:'1px solid var(--sf-border)',marginBottom:'0',background:'var(--sf-bg2)',flexWrap:'wrap',gap:'10px'}},
        h('div',null,
          h('p',{className:'sf-eyebrow'},'Step 1 of 5 — Select Company'),
          h('p',{className:'sf-muted',style:{fontSize:'11px',marginTop:'4px'}},'Choose a company to begin the financial event simulation.')
        ),
        h('div',{style:{display:'flex',alignItems:'center',gap:'8px',flexWrap:'wrap'}},
          this.props.onBack && h('button',{className:'sf-btn sf-btn-sm',onClick:function(){ self.props.onBack(); }}, icon('arrowLeft',12),' Mode'),
          this.props.onIntro && h('button',{className:'sf-btn sf-btn-sm',onClick:function(){ self.props.onIntro(); }}, icon('home',12),' Intro'),
          icon('search',14,'sf-dim'),
          h('input',{className:'sf-input',placeholder:'Search symbol or sector…',value:q,onChange:function(e){self.setState({q:e.target.value});},style:{width:'200px'}})
        )
      ),
      h('div',{className:'company-grid-71'},
        list.map(function(c){
          return h('button',{key:c.symbol,className:'company-card-71',onClick:function(){ self.props.onPick(c); }},
            h('div',{className:'cc-sym'},c.symbol),
            h('div',{className:'cc-name'},c.name),
            h('div',{className:'cc-meta'},
              h('span',{className:'sf-badge sf-badge-cyan',style:{fontSize:'9px'}},c.cap),
              c.sector&&h('span',{className:'sf-badge sf-badge-gray',style:{fontSize:'9px'}},c.sector)
            )
          );
        })
      )
    );
  };
  return CompanyPicker;
}(R.Component));

/* ═══════════════════════════════════════════════════════════════════
   EVENT PICKER
   ═══════════════════════════════════════════════════════════════════ */
function EventPicker(props){
  var evs=props.events.filter(function(e){ return e.symbol===props.company.symbol; });
  if(!evs.length) return h('div',{className:'sf-content sf-p'},
    h('p',{className:'sf-label',style:{marginBottom:'8px'}},'No events available'),
    h('p',{className:'sf-muted',style:{fontSize:'12px'}},'No historical earnings events recorded for '+props.company.symbol+'. Please select a different company.'),
    h('button',{className:'sf-btn sf-mt',onClick:function(){ props.onBack&&props.onBack(); }}, icon('arrowLeft',14),' Back to Companies')
  );
  return h('div',{className:'sf-content'},
    h('div',{className:'sf-p-sm sf-flex-between',style:{borderBottom:'1px solid var(--sf-border)',background:'var(--sf-bg2)',flexWrap:'wrap',gap:'8px'}},
      h('div',null,
        h('p',{className:'sf-eyebrow'},'Step 2 of 5 — Select Historical Event'),
        h('p',{className:'sf-muted',style:{fontSize:'11px',marginTop:'4px'}},
          props.company.name+' — '+evs.length+' recorded earnings event'+(evs.length!==1?'s':''))
      ),
      h('div',{style:{display:'flex',gap:'8px'}},
        h('button',{className:'sf-btn sf-btn-sm',onClick:function(){ props.onBack&&props.onBack(); }}, icon('arrowLeft',12),' Change Company')
      )
    ),
    h('div',{className:'event-list-71'},
      evs.map(function(e){
        var pre=e.pre_return_pct||0;
        return h('button',{key:e.id,className:'event-row-71',onClick:function(){ props.onPick(e); }},
          h('div',null,
            h('div',{className:'er-title'},e.quarter+' Earnings Announcement'),
            h('div',{className:'er-meta'},'Reaction date: '+e.reaction_date+' · '+e.cap+(e.sector?' · '+e.sector:''))
          ),
          h('div',{className:'er-pre'},
            h('div',{style:{fontSize:'10px',color:'var(--sf-text3)',marginBottom:'2px'}},'Pre-event return'),
            h('div',{className:'er-pct',style:{color:pre>=0?'var(--sf-green)':'var(--sf-red)'}},
              (pre>=0?'+':'')+pre.toFixed(2)+'%')
          ),
          icon('arrowRight',14,'sf-dim')
        );
      })
    )
  );
}

/* ═══════════════════════════════════════════════════════════════════
   PREDICTION STAGE
   ═══════════════════════════════════════════════════════════════════ */
var PredictionStage=(function(_s){
  function PredictionStage(p){ _s.call(this,p); this.state={dir:null,pct:0}; }
  PredictionStage.prototype=Object.create(_s.prototype);
  PredictionStage.prototype.constructor=PredictionStage;
  PredictionStage.prototype.componentDidMount=function(){
    var ev=this.props.event;
    Speech.stop();
    Speech.say(ev.company+' announced its '+ev.quarter+' results. Based on the available financial indicators, what is your prediction for the market reaction?');
  };
  PredictionStage.prototype.render=function(){
    var self=this; var s=this.state; var ev=this.props.event;
    var opts=[
      {id:'up',   iconName:'trendUp',   label:'Positive Reaction',  sub:'Stock appreciates more than +1.5% on reaction day',  cls:'selected-up'},
      {id:'down', iconName:'trendDown', label:'Negative Reaction',   sub:'Stock declines more than -1.5% on reaction day',    cls:'selected-down'},
      {id:'flat', iconName:'minus',     label:'Neutral Reaction',    sub:'Price remains within the -1.5% to +1.5% band',      cls:'selected-flat'}
    ];
    var pctColor=s.pct>1.5?'var(--sf-green)':s.pct<-1.5?'var(--sf-red)':'var(--sf-text2)';
    return h('div',{className:'sf-content'},
      h('div',{className:'sf-p-sm sf-flex-between',style:{borderBottom:'1px solid var(--sf-border)',background:'var(--sf-bg2)',marginBottom:'0',flexWrap:'wrap',gap:'8px'}},
        h('div',null,
          h('p',{className:'sf-eyebrow'},'Step 3 of 5 — Submit Prediction'),
          h('p',{className:'sf-muted',style:{fontSize:'11px',marginTop:'4px'}},'Commit your prediction before the machine learning output is revealed.')
        ),
        h('button',{className:'sf-btn sf-btn-sm',onClick:function(){ self.props.onBack&&self.props.onBack(); }}, icon('arrowLeft',12),' Change Event')
      ),
      h('div',{className:'pred-layout'},
        // Context panel
        h('div',{className:'pred-context'},
          h('div',{className:'pred-context-card'},
            h('div',{className:'pcc-title'},'Financial Event'),
            h('div',{className:'pcc-company'},ev.company),
            h('div',{className:'pcc-sym'},ev.symbol+' · '+ev.cap),
            h('div',{className:'sf-divider',style:{margin:'10px 0'}}),
            h('div',{className:'pred-fin-row'}, h('span',{className:'label'},'Quarter'), h('span',{className:'val'},ev.quarter)),
            h('div',{className:'pred-fin-row'}, h('span',{className:'label'},'Reaction Date'), h('span',{className:'val'},ev.reaction_date)),
            h('div',{className:'pred-fin-row'}, h('span',{className:'label'},'Sector'), h('span',{className:'val'},ev.sector||ev.cap)),
            h('div',{className:'pred-fin-row'}, h('span',{className:'label'},'Pre-Event Return'), h('span',{className:'val',style:{color:(ev.pre_return_pct>=0?'var(--sf-green)':'var(--sf-red)')}}, (ev.pre_return_pct>=0?'+':'')+((ev.pre_return_pct||0).toFixed(2))+'%')),
            ev.relative_volume!=null&&h('div',{className:'pred-fin-row'}, h('span',{className:'label'},'Relative Volume'), h('span',{className:'val'},(+ev.relative_volume||0).toFixed(2)+'x')),
            ev.silent_days!=null&&h('div',{className:'pred-fin-row'}, h('span',{className:'label'},'Silent Days Prior'), h('span',{className:'val'},ev.silent_days)),
            ev.reported_prior_growth!=null&&h('div',{className:'pred-fin-row'}, h('span',{className:'label'},'Prior Quarter Growth'), h('span',{className:'val'},(+ev.reported_prior_growth||0).toFixed(1)+'%'))
          ),
          h('div',{className:'pred-context-card',style:{padding:'12px 14px',background:'var(--sf-bg2)'}},
            h('div',{className:'pcc-title',style:{marginBottom:'6px'}},'Prediction Guidelines'),
            h('p',{style:{fontSize:'11px',color:'var(--sf-text2)',lineHeight:'1.7'}},
              'Your prediction should be based solely on the pre-announcement indicators shown above. The machine learning prediction will be revealed after you submit.')
          )
        ),
        // Prediction panel
        h('div',{className:'pred-panel'},
          h('div',{className:'sf-card'},
            h('div',{className:'sf-card-head'},
              h('span',{className:'sf-label'},'Select Market Reaction')
            ),
            h('div',{className:'sf-card-body',style:{padding:'12px'}},
              h('div',{className:'pred-options'},
                opts.map(function(opt){
                  var chosen=s.dir===opt.id;
                  return h('button',{
                    key:opt.id,
                    className:'pred-option '+(chosen?opt.cls:''),
                    onClick:function(){ self.setState({dir:opt.id}); }
                  },
                    h('div',{className:'pred-option-icon',style:{display:'flex',alignItems:'center',justifyContent:'center',width:'32px',height:'32px'}},
                      icon(opt.iconName,20,opt.id==='up'?'sf-green':opt.id==='down'?'sf-red':'sf-muted')),
                    h('div',{className:'pred-option-text'},
                      h('div',{className:'pred-option-label'},opt.label),
                      h('div',{className:'pred-option-sub'},opt.sub)
                    ),
                    h('div',{className:'pred-check',style:chosen?{borderColor:'var(--sf-cyan)',background:'var(--sf-cyan)'}:{}})
                  );
                })
              )
            )
          ),
          h('div',{className:'pred-pct-box'},
            h('div',{className:'pred-pct-label'},'Percentage Estimate (optional)'),
            h('div',{className:'pred-pct-value',style:{color:pctColor}},
              (s.pct>0?'+':'')+parseFloat(s.pct).toFixed(1)+'%'),
            h('input',{type:'range',min:-20,max:20,step:0.5,value:s.pct,
              style:{width:'100%',accentColor:'var(--sf-cyan)'},
              onChange:function(e){
                var v=parseFloat(e.target.value);
                self.setState({pct:v, dir:v>1.5?'up':v<-1.5?'down':'flat'});
              }})
          ),
          h('button',{
            className:'sf-btn sf-btn-primary sf-btn-block',disabled:!s.dir,
            style:{marginTop:'10px'},
            onClick:function(){ self.props.onPredict({direction:s.dir,pct:s.pct}); }
          }, 'Submit Prediction ', icon('arrowRight',14))
        )
      )
    );
  };
  return PredictionStage;
}(R.Component));

/* ═══════════════════════════════════════════════════════════════════
   AI ANALYSIS STAGE
   ═══════════════════════════════════════════════════════════════════ */
var AIAnalysisStage=(function(_s){
  function AIAnalysisStage(p){ _s.call(this,p); }
  AIAnalysisStage.prototype=Object.create(_s.prototype);
  AIAnalysisStage.prototype.constructor=AIAnalysisStage;
  AIAnalysisStage.prototype.componentDidMount=function(){
    var ev=this.props.event;
    var preds=ev.predictions||{}; var keys=Object.keys(preds);
    var aiPct=keys.length?+preds[keys[0]]:0;
    var dir=aiPct>1.5?'positive':aiPct<-1.5?'negative':'neutral';
    Speech.stop();
    Speech.say('The machine learning model has processed the available financial features for '+ev.company+'. Its prediction is a '+dir+' market reaction, with an estimated return of '+(aiPct>0?'plus ':'')+aiPct.toFixed(1)+' percent. Click Reveal Outcome to see what actually happened.');
  };
  AIAnalysisStage.prototype.render=function(){
    var ev=this.props.event; var hp=this.props.humanPrediction; var onReveal=this.props.onReveal;
    var preds=ev.predictions||{}; var keys=Object.keys(preds);
    var model=keys[0]||'Mean Baseline'; var aiPct=keys.length?+preds[keys[0]]:0;
    var aiDir=aiPct>1.5?'Positive':aiPct<-1.5?'Negative':'Neutral';
    var aiColor=aiPct>1.5?'var(--sf-green)':aiPct<-1.5?'var(--sf-red)':'var(--sf-text2)';
    var hColor=hp.pct>1.5?'var(--sf-green)':hp.pct<-1.5?'var(--sf-red)':'var(--sf-text2)';
    var features=[
      {label:'Pre-Event Return',val:(ev.pre_return_pct||0).toFixed(2)+'%',w:Math.min(100,Math.abs(ev.pre_return_pct||0)*5)},
      {label:'Relative Volume',val:(ev.relative_volume||0).toFixed(2)+'x',w:Math.min(100,(ev.relative_volume||1)*30)},
      {label:'Prior Quarter Growth',val:(ev.reported_prior_growth||0).toFixed(1)+'%',w:Math.min(100,Math.abs(ev.reported_prior_growth||0)*4)},
      {label:'Silent Days',val:String(ev.silent_days||'N/A'),w:Math.min(100,(ev.silent_days||0)*8)}
    ];
    return h('div',{className:'sf-content'},
      h('div',{className:'sf-p-sm sf-flex-between',style:{borderBottom:'1px solid var(--sf-border)',background:'var(--sf-bg2)',marginBottom:'0',flexWrap:'wrap',gap:'8px'}},
        h('div',null,
          h('p',{className:'sf-eyebrow'},'Step 4 of 5 — ML Model Analysis'),
          h('p',{className:'sf-muted',style:{fontSize:'11px',marginTop:'4px'}},'Comparison of your prediction with the trained machine learning model output.')
        ),
        h('button',{className:'sf-btn sf-btn-sm',onClick:function(){ self.props.onBack&&self.props.onBack(); }}, icon('arrowLeft',12),' Edit Prediction')
      ),
      h('div',{className:'ai-pred-screen'},
        h('div',{className:'ai-pred-compare'},
          h('div',{className:'ai-pred-card human-card'},
            h('div',{className:'apc-label'},'Your Prediction'),
            h('div',{className:'apc-dir',style:{color:hColor}},hp.direction.charAt(0).toUpperCase()+hp.direction.slice(1)),
            h('div',{className:'apc-pct',style:{color:hColor}}, (hp.pct>0?'+':'')+hp.pct.toFixed(1)+'%'),
            h('div',{className:'apc-note'},'Submitted before model output was revealed')
          ),
          h('div',{className:'ai-pred-card model-card'},
            h('div',{className:'apc-label'},'ML Model — '+model),
            h('div',{className:'apc-dir',style:{color:aiColor}},aiDir),
            h('div',{className:'apc-pct',style:{color:aiColor}}, (aiPct>0?'+':'')+aiPct.toFixed(2)+'%'),
            h('div',{className:'apc-note'},'Trained on 107 historical events. No future data used in prediction.')
          )
        ),
        h('div',{className:'ai-features'},
          h('div',{style:{fontSize:'10px',fontWeight:'700',letterSpacing:'0.8px',textTransform:'uppercase',color:'var(--sf-text3)',marginBottom:'10px'}},'Key Input Features Used'),
          features.map(function(f){
            return h('div',{key:f.label,className:'ai-feat-row'},
              h('span',{className:'af-label'},f.label),
              h('div',{className:'af-bar-wrap'},
                h('div',{className:'af-bar'},
                  h('div',{className:'af-fill',style:{width:f.w+'%'}})
                )
              ),
              h('span',{className:'af-val'},f.val)
            );
          })
        ),
        h('div',{className:'sf-flex sf-gap-sm'},
          h('button',{className:'sf-btn sf-btn-primary',onClick:onReveal}, 'Reveal Historical Outcome ', icon('arrowRight',14))
        )
      )
    );
  };
  return AIAnalysisStage;
}(R.Component));

/* ═══════════════════════════════════════════════════════════════════
   OUTCOME REVEAL
   ═══════════════════════════════════════════════════════════════════ */
var OutcomeStage=(function(_s){
  function OutcomeStage(p){ _s.call(this,p); }
  OutcomeStage.prototype=Object.create(_s.prototype);
  OutcomeStage.prototype.constructor=OutcomeStage;
  OutcomeStage.prototype.componentDidMount=function(){
    var r=this.props.result; var hp=this.props.humanPrediction;
    var outcome=r.winner==='human'?'Your prediction was more accurate than the machine learning model.'
      :r.winner==='ai'?'The machine learning model outperformed the human prediction on this event.'
      :'Both predictions were of comparable accuracy on this event.';
    Speech.stop();
    Speech.say('Historical outcome: '+(r.actual_pct>0?'plus ':'')+r.actual_pct.toFixed(2)+' percent. '+outcome+' Human prediction error: '+r.human_err.toFixed(2)+' percentage points. Model prediction error: '+r.ai_err.toFixed(2)+' percentage points.');
  };
  OutcomeStage.prototype.render=function(){
    var self=this; var result=this.props.result; var hp=this.props.humanPrediction; var ev=this.props.event;
    var actual=result.actual_pct; var aiPct=result.ai_pct; var hPct=hp.pct;
    var winner=result.winner;
    function fmt(n){ return (n>=0?'+':'')+Number(n).toFixed(2)+'%'; }
    function col(n){ return n>=1.5?'var(--sf-green)':n<=-1.5?'var(--sf-red)':'var(--sf-text2)'; }
    function dirStr(n){ return n>=1.5?'Positive':n<=-1.5?'Negative':'Neutral'; }
    var analysis=winner==='human'
      ?'The human prediction was closer to the actual outcome. This may reflect domain intuition or fortunate alignment with market conditions on this particular event.'
      :winner==='ai'
      ?'The machine learning model achieved a lower prediction error. This is consistent with the model\'s training on historical earnings-reaction patterns.'
      :'Both predictions achieved comparable accuracy on this event. The difference in absolute error was less than 0.5 percentage points.';
    return h('div',{className:'sf-content'},
      h('div',{className:'sf-p-sm',style:{borderBottom:'1px solid var(--sf-border)',background:'var(--sf-bg2)',marginBottom:'0'}},
        h('p',{className:'sf-eyebrow'},'Step 5 of 5 — Historical Outcome'),
        h('p',{className:'sf-muted',style:{fontSize:'11px',marginTop:'4px'}},ev.company+' · '+ev.quarter+' · Reaction date: '+ev.reaction_date)
      ),
      h('div',{className:'reveal-screen'},
        h('div',{className:'reveal-cards'},
          h('div',{className:'reveal-card '+(winner==='human'?'winner':'')},
            h('div',{className:'rc-label'},'Your Prediction'),
            h('div',{className:'rc-value',style:{color:col(hPct)}},fmt(hPct)),
            h('div',{className:'rc-dir',style:{color:col(hPct)}},dirStr(hPct)),
            h('div',{className:'rc-err'},'Error: '+result.human_err.toFixed(2)+' pp'),
            h('div',{className:'rc-verdict '+(winner==='human'?'verdict-win':winner==='tie'?'verdict-tie':'verdict-lose')},
              winner==='human'?'More Accurate':winner==='tie'?'Tied':'Less Accurate')
          ),
          h('div',{className:'reveal-card',style:{borderColor:'var(--sf-cyan)',boxShadow:'0 0 0 1px var(--sf-cyan) inset'}},
            h('div',{className:'rc-label'},'Actual Outcome'),
            h('div',{className:'rc-value',style:{color:col(actual)}},fmt(actual)),
            h('div',{className:'rc-dir',style:{color:col(actual)}},dirStr(actual)),
            h('div',{className:'rc-err'},ev.quarter+' · Historical exchange data'),
            h('div',{className:'sf-badge sf-badge-cyan',style:{marginTop:'4px'}},'Verified')
          ),
          h('div',{className:'reveal-card '+(winner==='ai'?'winner':'')},
            h('div',{className:'rc-label'},'ML Model Prediction'),
            h('div',{className:'rc-value',style:{color:col(aiPct)}},fmt(aiPct)),
            h('div',{className:'rc-dir',style:{color:col(aiPct)}},dirStr(aiPct)),
            h('div',{className:'rc-err'},'Error: '+result.ai_err.toFixed(2)+' pp'),
            h('div',{className:'rc-verdict '+(winner==='ai'?'verdict-win':winner==='tie'?'verdict-tie':'verdict-lose')},
              winner==='ai'?'More Accurate':winner==='tie'?'Tied':'Less Accurate')
          )
        ),
        h('div',{className:'outcome-summary'},
          h('div',{className:'os-title'},
            winner==='human'?'Human Prediction Superior':winner==='ai'?'Model Prediction Superior':'Comparable Accuracy'),
          h('div',{className:'os-text'},analysis+' This was one event among 38 historical test cases. Individual outcomes do not constitute statistically significant conclusions.')
        ),
        h('div',{className:'reveal-actions'},
          h('button',{className:'sf-btn sf-btn-primary',onClick:function(){ self.props.onNext&&self.props.onNext(); }}, 'Next Event ', icon('arrowRight',14)),
          h('button',{className:'sf-btn',onClick:function(){ self.props.onChangeCompany&&self.props.onChangeCompany(); }}, icon('arrowLeft',14),' Change Company'),
          h('button',{className:'sf-btn',onClick:function(){ self.props.onRestart&&self.props.onRestart(); }}, icon('reset',14),' New Session')
        )
      )
    );
  };
  return OutcomeStage;
}(R.Component));

/* ═══════════════════════════════════════════════════════════════════
   PERFORMANCE ANALYTICS
   ═══════════════════════════════════════════════════════════════════ */
function AnalyticsScreen(props){
  var d=props.data||{}; var session=props.session||{};
  var total=session.total||0;
  var hAcc=total>0?Math.round((session.human||0)/total*100):0;
  var aAcc=total>0?Math.round((session.ai||0)/total*100):0;
  return h('div',{className:'sf-content'},
    h('div',{className:'analytics-screen'},
      h('div',{className:'sf-flex-between sf-mb'},
        h('div',null,
          h('p',{className:'sf-eyebrow',style:{marginBottom:'4px'}},'Performance Analytics'),
          h('h2',{className:'sf-h2'},'Comparative Prediction Performance')
        ),
        h('button',{className:'sf-btn',onClick:function(){ props.onReset&&props.onReset(); }}, icon('reset',14),' Reset Session')
      ),
      h('div',{className:'analytics-kpi'},
        [{label:'Completed Events',val:String(total),sub:'Interactive simulation rounds',color:'var(--sf-text)'},
         {label:'Human Accuracy',val:hAcc+'%',sub:String(session.human||0)+' correct predictions',color:'var(--sf-blue)'},
         {label:'Model Accuracy',val:aAcc+'%',sub:String(session.ai||0)+' correct predictions',color:'var(--sf-cyan)'},
         {label:'Best Streak',val:String(d.best_streak||0),sub:'Consecutive human wins',color:'var(--sf-gold)'}
        ].map(function(k,i){
          return h('div',{key:i,className:'analytics-kpi-card'},
            h('div',{className:'akc-label'},k.label),
            h('div',{className:'akc-value',style:{color:k.color}},k.val),
            h('div',{className:'akc-sub'},k.sub)
          );
        })
      ),
      h('div',{className:'analytics-chart'},
        h('div',{className:'analytics-chart-title'},'Prediction Accuracy — Interactive Session'),
        h('div',{className:'analytics-bar-row'},
          h('div',{className:'analytics-bar-label'},'Human'),
          h('div',{className:'analytics-bar-track'},
            h('div',{className:'analytics-bar-fill',style:{width:hAcc+'%',background:'var(--sf-blue)'}})
          ),
          h('div',{className:'analytics-bar-val'},hAcc+'%')
        ),
        h('div',{className:'analytics-bar-row'},
          h('div',{className:'analytics-bar-label'},'ML Model'),
          h('div',{className:'analytics-bar-track'},
            h('div',{className:'analytics-bar-fill',style:{width:aAcc+'%',background:'var(--sf-cyan)'}})
          ),
          h('div',{className:'analytics-bar-val'},aAcc+'%')
        ),
        h('div',{className:'analytics-bar-row',style:{marginTop:'4px'}},
          h('div',{className:'analytics-bar-label'},'RF Dir. Acc.'),
          h('div',{className:'analytics-bar-track'},
            h('div',{className:'analytics-bar-fill',style:{width:'57.9%',background:'var(--sf-cyan2)'}})
          ),
          h('div',{className:'analytics-bar-val'},'57.9%'),
          h('span',{style:{fontSize:'10px',color:'var(--sf-text3)',marginLeft:'8px'}},'Actual research metric (38 test events)')
        )
      ),
      h('div',{className:'analytics-disclaimer'},
        'Interactive simulation results reflect individual session performance and are not equivalent to experimental validation metrics. The official Random Forest Classifier achieved 50.0% test accuracy (macro-F1: 0.365) on 38 held-out events using chronological splits. Individual session results will vary depending on event selection and participant decisions.'
      )
    )
  );
}

/* ═══════════════════════════════════════════════════════════════════
   TECHNICAL EVALUATION DASHBOARD
   ═══════════════════════════════════════════════════════════════════ */
function TechScreen(props){
  var rm=REAL_METRICS;
  function fmt2(n){ return Number(n).toFixed(2); }
  function fmtPct(n){ return Number(n).toFixed(1)+'%'; }

  return h('div',{className:'sf-content'},
    h('div',{className:'tech-screen'},
      h('div',{className:'sf-flex-between sf-mb'},
        h('div',null,
          h('p',{className:'sf-eyebrow',style:{marginBottom:'4px'}},'Technical Evaluation'),
          h('h2',{className:'sf-h2'},'Research Methodology and Experimental Results')
        ),
        h('div',{className:'sf-flex sf-gap-sm'},
          h('span',{className:'sf-badge sf-badge-cyan'},'107 Train'),
          h('span',{className:'sf-badge sf-badge-gray'},'19 Validation'),
          h('span',{className:'sf-badge sf-badge-gold'},'38 Test')
        )
      ),

      // Problem Statement
      h('div',{className:'tech-section'},
        h('div',{className:'tech-section-head'},'Problem Statement'),
        h('p',{style:{fontSize:'12px',color:'var(--sf-text2)',lineHeight:'1.8'}},
          'Can a machine learning model, trained exclusively on pre-announcement financial indicators, predict the direction and magnitude of stock market reactions to quarterly earnings announcements? This project investigates this question using a chronological train-validate-test protocol on 164 historical NSE earnings events.')
      ),

      // System Architecture
      h('div',{className:'tech-section'},
        h('div',{className:'tech-section-head'},'System Architecture'),
        h('div',{className:'tech-arch-row'},
          ['Financial Data','Preprocessing','Feature Engineering','ML Models','Evaluation','Prediction Engine','Interactive Dashboard'].map(function(stage,i){
            return [
              i>0?h('div',{key:'a'+i,className:'tech-arch-arrow'},'→'):null,
              h('div',{key:stage,className:'tech-arch-stage'},stage)
            ];
          })
        )
      ),

      // Regression Results
      h('div',{className:'tech-section'},
        h('div',{className:'tech-section-head'},'Regression Results — Test Set (38 Events)'),
        h('div',{className:'sf-card'},
          h('table',{className:'tech-table'},
            h('thead',null,
              h('tr',null,
                h('th',null,'Model'),
                h('th',null,'Val MAE (pp)'),
                h('th',null,'Test MAE (pp)'),
                h('th',null,'Test RMSE (pp)'),
                h('th',null,'Dir. Accuracy'),
                h('th',null,''),
                h('th',null,'Status')
              )
            ),
            h('tbody',null,
              Object.keys(rm.regression).map(function(name){
                var m=rm.regression[name];
                return h('tr',{key:name},
                  h('td',{className:m.selected?'selected-row':''},name),
                  h('td',null,fmt2(m.val_mae)),
                  h('td',null,fmt2(m.test_mae)),
                  h('td',null,fmt2(m.test_rmse)),
                  h('td',{style:{color:m.dir_acc>50?'var(--sf-green)':'var(--sf-text)'}},fmtPct(m.dir_acc)),
                  h('td',null,
                    h('div',{className:'metric-bar'},
                      h('div',{className:'metric-fill',style:{width:Math.min(100,(100-m.test_mae/6*100))+'%'}})
                    )
                  ),
                  h('td',null,m.selected?h('span',{className:'sf-badge sf-badge-green'},'Selected'):h('span',{className:'sf-badge sf-badge-gray'},'Evaluated'))
                );
              })
            )
          )
        ),
        h('p',{style:{fontSize:'11px',color:'var(--sf-text3)',marginTop:'8px',lineHeight:'1.6'}},
          'Model selected on validation MAE before test evaluation. The Mean Baseline achieved lowest validation MAE (2.86 pp), demonstrating that simple statistical baselines can outperform complex algorithms on small financial datasets.')
      ),

      // Classification Results
      h('div',{className:'tech-section'},
        h('div',{className:'tech-section-head'},'Classification Results — Test Set (38 Events)'),
        h('div',{className:'sf-card'},
          h('table',{className:'tech-table'},
            h('thead',null,
              h('tr',null,
                h('th',null,'Model'),
                h('th',null,'Test Accuracy'),
                h('th',null,'Macro F1-Score'),
                h('th',null,'Test Events'),
                h('th',null,'Accuracy Bar')
              )
            ),
            h('tbody',null,
              Object.keys(rm.classification).map(function(name){
                var m=rm.classification[name];
                return h('tr',{key:name},
                  h('td',null,name),
                  h('td',{style:{color:'var(--sf-cyan)',fontWeight:'700'}},fmtPct(m.test_acc)),
                  h('td',null,fmt2(m.macro_f1/100)),
                  h('td',null,String(m.n_test)),
                  h('td',null,
                    h('div',{className:'metric-bar'},
                      h('div',{className:'metric-fill',style:{width:m.test_acc+'%'}})
                    )
                  )
                );
              })
            )
          )
        )
      ),

      // Research Methodology
      h('div',{className:'tech-section'},
        h('div',{className:'tech-section-head'},'Research Methodology'),
        h('div',{className:'tech-info-grid'},
          [
            {dt:'Data Split',dd:'Chronological — 107 training / 19 validation / 38 test events. No shuffle. Models never see future events during training or hyperparameter selection.'},
            {dt:'Leakage Control',dd:'Reaction-day prices excluded from all model inputs. Features captured at Te-1 close. Hyperparameters selected before test evaluation.'},
            {dt:'Feature Set',dd:'8 pre-announcement features: revenue YoY growth, PAT growth, operating margin, EPS momentum, pre-event return, relative volume, silent days, prior quarter growth.'},
            {dt:'Target Variable',dd:'Reaction-day close-to-close return (%). Also encoded as 3-class label: Up (>+1.5%), Down (<-1.5%), Flat (within band).'},
            {dt:'Model Selection',dd:'Model chosen on validation MAE only. Mean Baseline selected (2.86 pp validation MAE). Test results reported after selection — not used for tuning.'},
            {dt:'Baseline Comparison',dd:'Mean Baseline outperformed Ridge, Random Forest and Gradient Boosting on validation set. This is a known phenomenon on small financial datasets with high noise.'}
          ].map(function(item,i){
            return h('div',{key:i,className:'tech-info-box'},
              h('dt',null,item.dt),
              h('dd',null,item.dd)
            );
          })
        )
      ),

      // Limitations
      h('div',{className:'tech-section'},
        h('div',{className:'tech-section-head'},'Limitations and Future Directions'),
        h('table',{className:'tech-table sf-card'},
          h('thead',null,
            h('tr',null, h('th',null,'Limitation'), h('th',null,'Impact'), h('th',null,'Proposed Improvement'))
          ),
          h('tbody',null,
            [
              ['Small category samples','Avg. 6 holdout cases per market-cap band','Expand dataset to 500+ events across 3+ years'],
              ['No causal inference','Features are correlational, not causal','Structural causal models; natural experiment design'],
              ['Single-market scope','NSE India only; patterns may not generalise','Cross-market validation (BSE, NYSE, NASDAQ)'],
              ['Static model','No online learning; concept drift not addressed','Rolling window retraining; drift detection'],
              ['No sentiment features','Excludes news, management tone, analyst revisions','NLP on earnings call transcripts and filings'],
              ['Transformer benchmark','Experimental; not deployed for event predictions','Larger sequence dataset; attention visualisation']
            ].map(function(row,i){
              return h('tr',{key:i},
                h('td',{style:{fontWeight:'600',color:'var(--sf-text)'}},row[0]),
                h('td',{style:{color:'var(--sf-text2)'}},row[1]),
                h('td',{style:{color:'var(--sf-text3)'}},row[2])
              );
            })
          )
        )
      )
    )
  );
}

/* ═══════════════════════════════════════════════════════════════════
   AI RESEARCH ASSISTANT (CHAT)
   ═══════════════════════════════════════════════════════════════════ */
var SUGGESTED_STUDENT=['What is earnings per share?','How does random forest work?','Why do ML models fail?','What is year-over-year growth?','Explain market capitalisation','Can AI predict markets perfectly?'];
var SUGGESTED_JUDGE=['Explain the chronological validation strategy','Why was Mean Baseline selected over Ridge?','What features are used for prediction?','How is leakage prevented in this study?','Describe the classification task','What are the main limitations?'];

function stripEmoji(str){
  return (str||'').replace(/[\u{1F300}-\u{1FFFF}]|[\u{2600}-\u{26FF}]|[\u{2700}-\u{27BF}]|[\u{FE00}-\u{FE0F}]|[\u{1F900}-\u{1F9FF}]/gu,'').replace(/\s{2,}/g,' ').trim();
}

var ChatScreen=(function(_s){
  function ChatScreen(p){ _s.call(this,p); this.state={msgs:[],input:'',loading:false,online:null,listening:false}; }
  ChatScreen.prototype=Object.create(_s.prototype);
  ChatScreen.prototype.constructor=ChatScreen;
  ChatScreen.prototype.componentDidMount=function(){
    var self=this;
    API('/api/ai/status').then(function(d){ self.setState({online:d.connected&&d.models&&d.models.length>0}); }).catch(function(){ self.setState({online:false}); });
  };
  ChatScreen.prototype.ask=function(q){
    if(!q||!q.trim()) return;
    var self=this;
    self.setState({msgs:self.state.msgs.concat([{role:'user',text:q}]),input:'',loading:true});
    post('/api/game/ask',{question:q,mode:self.props.mode||'student',context:self.props.context||{}})
      .then(function(r){
        var ans=stripEmoji(r.answer);
        self.setState({msgs:self.state.msgs.concat([{role:'assistant',text:ans,source:r.source,model:r.model}]),loading:false});
        Speech.stop(); Speech.say(ans.slice(0,350));
      })
      .catch(function(err){ self.setState({msgs:self.state.msgs.concat([{role:'assistant',text:err.message,source:'error'}]),loading:false}); });
  };
  ChatScreen.prototype.startVoice=function(){
    var SR=window.SpeechRecognition||window.webkitSpeechRecognition; if(!SR) return;
    var self=this; var rec=new SR(); rec.lang='en-IN';
    rec.onresult=function(e){ var t=e.results[0][0].transcript; self.setState({listening:false}); self.ask(t); };
    rec.onend=function(){ self.setState({listening:false}); };
    rec.onerror=function(){ self.setState({listening:false}); };
    rec.start(); self.setState({listening:true});
  };
  ChatScreen.prototype.render=function(){
    var self=this; var s=this.state; var mode=this.props.mode||'student';
    var qs=mode==='judge'?SUGGESTED_JUDGE:SUGGESTED_STUDENT;
    var SR=window.SpeechRecognition||window.webkitSpeechRecognition;
    return h('div',{className:'chat-screen'},
      h('div',{className:'chat-status'},
        h('div',{className:'sf-status-dot',style:{background:s.online===null?'var(--sf-gold)':s.online?'var(--sf-green)':'var(--sf-gold)'}}),
        s.online===null?'Connecting to AI assistant…':s.online?'AI Research Assistant — Ollama Connected':'AI Research Assistant — Offline Fallback'
      ),
      h('div',{className:'chat-suggested'},
        qs.map(function(q){ return h('button',{key:q,className:'chat-sug-btn',onClick:function(){ self.ask(q); }},q); })
      ),
      h('div',{className:'chat-messages'},
        s.msgs.length===0&&h('div',{className:'chat-msg assistant'},
          h('div',{className:'msg-label'},'AI Research Assistant'),
          h('div',null,mode==='judge'
            ?'Ask technical questions about the ML methodology, model architecture, chronological validation strategy, evaluation metrics, or experimental results.'
            :'Ask me to explain any financial concept, machine learning term, or how the prediction system works. I will provide clear, concise explanations.')
        ),
        s.msgs.map(function(m,i){
          return h('div',{key:i,className:'chat-msg '+m.role},
            m.role==='assistant'&&h('div',{className:'msg-label'},'AI Research Assistant'),
            h('div',null,m.text),
            m.source&&h('div',{className:'msg-source'},'Source: '+m.source+(m.model?' · '+m.model:''))
          );
        }),
        s.loading&&h('div',{className:'chat-msg assistant'},
          h('div',{className:'msg-label'},'AI Research Assistant'),
          h('div',{className:'sf-flex sf-gap-sm'},h('span',{className:'sf-spin'}),h('span',null,' Processing query…'))
        )
      ),
      h('div',{className:'chat-input-area'},
        SR&&h('button',{className:'chat-mic-btn '+(s.listening?'active':''),onClick:function(){ self.startVoice(); },title:'Voice input'},
          icon('mic',15)),
        h('input',{className:'sf-input',placeholder:'Enter your question…',value:s.input,
          onChange:function(e){ self.setState({input:e.target.value}); },
          onKeyDown:function(e){ if(e.key==='Enter'&&!e.shiftKey){ e.preventDefault(); self.ask(s.input); }},
          style:{flex:1}
        }),
        h('button',{className:'sf-btn sf-btn-primary',onClick:function(){ self.ask(s.input); },disabled:s.loading||!s.input.trim()},
          icon('arrowRight',14))
      )
    );
  };
  return ChatScreen;
}(R.Component));

/* ═══════════════════════════════════════════════════════════════════
   AI ASSISTANT FLOATING HELPER
   ═══════════════════════════════════════════════════════════════════ */
var AssistantHelper=(function(_s){
  function AssistantHelper(p){ _s.call(this,p); this.state={open:false,tip:0,sub:''}; }
  AssistantHelper.prototype=Object.create(_s.prototype);
  AssistantHelper.prototype.constructor=AssistantHelper;
  AssistantHelper.prototype.componentDidMount=function(){
    var self=this;
    Speech.setSub(function(t){ self.setState({sub:t}); });
  };
  AssistantHelper.prototype.componentWillUnmount=function(){
    Speech.setSub(null);
  };
  AssistantHelper.prototype.render=function(){
    var self=this; var s=this.state;
    var tips=this.props.judgeMode?[
      'The Mean Baseline outperformed Ridge on validation — a known result with small noisy datasets.',
      'Chronological splits prevent look-ahead bias. Test set is never used for model selection.',
      'All 8 input features are captured before the earnings reaction day. No future data leaks into training.'
    ]:[
      'An earnings announcement is when a company publicly reports its quarterly financial results.',
      'A stock\'s reaction to earnings depends on whether results exceeded or fell short of market expectations.',
      'Machine learning models find statistical patterns, but financial markets contain significant unpredictable components.'
    ];
    return h('div',{className:'sf-flex-col',style:{position:'fixed',bottom:'20px',right:'20px',zIndex:200,alignItems:'flex-end',gap:'8px'}},
      h('div',{className:'sf-subtitle-bar '+(s.sub?'':'hidden')},s.sub),
      s.open&&h('div',{className:'sf-assist-bubble'},
        h('div',{className:'sf-assist-title'},'AI Research Assistant'),
        h('div',{className:'sf-assist-tip'},tips[s.tip%tips.length]),
        h('div',{className:'sf-assist-actions'},
          h('button',{className:'sf-btn sf-btn-sm',onClick:function(){ var n=(s.tip+1)%tips.length; self.setState({tip:n}); Speech.stop(); Speech.say(tips[n]); }},'Next Insight'),
          h('button',{className:'sf-btn sf-btn-sm sf-btn-ghost',onClick:function(){ Speech.stop(); self.setState({sub:''}); }},'Stop')
        )
      ),
      h('button',{className:'sf-assist-toggle',onClick:function(){ self.setState({open:!s.open}); },title:'AI Research Assistant'},
        icon('cpu',18,'sf-cyan'))
    );
  };
  return AssistantHelper;
}(R.Component));

/* ═══════════════════════════════════════════════════════════════════
   MAIN APPLICATION
   ═══════════════════════════════════════════════════════════════════ */
var NAV_TABS=[
  {id:'simulation',label:'Simulation',icon:'target'},
  {id:'analytics',label:'Analytics',icon:'barChart'},
  {id:'technical',label:'Technical Evaluation',icon:'cpu'},
  {id:'assistant',label:'AI Assistant',icon:'mic'},
  {id:'walkthrough',label:'Architecture',icon:'layers'}
];

var GameApp=(function(_s){
  function GameApp(p){
    _s.call(this,p);
    this.state={
      phase:'intro',    // intro | mode | simulation | main
      mode:null,
      tab:'simulation',
      gameStage:0,      // 0=company 1=event 2=predict 3=ai 4=loading 5=outcome
      roster:[],events:[],modelData:null,
      company:null,event:null,humanPred:null,roundResult:null,
      scoreboard:null,
      session:{human:0,ai:0,tie:0,total:0,streak:0},
      presMode:false,
      error:''
    };
  }
  GameApp.prototype=Object.create(_s.prototype);
  GameApp.prototype.constructor=GameApp;

  GameApp.prototype.componentDidMount=function(){
    var self=this;
    Promise.all([
      API('/api/game/events'),
      API('/api/game/scoreboard'),
      API('/api/terminal/model-evidence').catch(function(){ return null; }),
      API('/api/terminal/overview').catch(function(){ return null; })
    ]).then(function(res){
      self.setState({
        events:res[0].events,
        scoreboard:res[1],
        modelData:res[2],
        roster:res[3]?(res[3].companies||[]).filter(function(c){ return c.price||c.fundamental_quarters>0; }):[]
      });
    }).catch(function(e){ self.setState({error:String(e.message||e)}); });
    // Keyboard shortcuts
    document.addEventListener('keydown',function(e){
      if(e.key==='F5'||e.key==='Escape'){ Speech.stop(); }
      if(e.key==='F11'){ self.setState(function(s){ return {presMode:!s.presMode}; }); }
    });
  };

  GameApp.prototype._rosterForGame=function(){
    var seen={}; var out=[]; var events=this.state.events; var roster=this.state.roster;
    events.forEach(function(e){
      if(!seen[e.symbol]){
        seen[e.symbol]=true;
        var full=null;
        for(var i=0;i<roster.length;i++){ if(roster[i].symbol===e.symbol){ full=roster[i]; break; } }
        out.push(full||{symbol:e.symbol,name:e.company,cap:e.cap,sector:e.sector});
      }
    });
    return out;
  };

  GameApp.prototype._pickCompany=function(c){
    Speech.stop(); Speech.say('Selected '+c.name+'. Please choose a historical earnings event to begin the simulation.');
    this.setState({company:c,gameStage:1});
  };

  GameApp.prototype._pickEvent=function(e){
    Speech.stop(); Speech.say(e.company+', '+e.quarter+' earnings. Review the financial indicators and submit your prediction.');
    this.setState({event:e,gameStage:2});
  };

  GameApp.prototype._submitPrediction=function(pred){
    this.setState({humanPred:pred,gameStage:3});
  };

  GameApp.prototype._revealOutcome=function(){
    var self=this; var ev=this.state.event; var hp=this.state.humanPred;
    this.setState({gameStage:4});
    post('/api/game/rounds',{event_id:ev.id,human_direction:hp.direction,human_pct:hp.pct})
      .then(function(result){
        var sess=self.state.session;
        self.setState({
          roundResult:result,
          scoreboard:result.scoreboard,
          gameStage:5,
          session:{
            human:sess.human+(result.winner==='human'?1:0),
            ai:sess.ai+(result.winner==='ai'?1:0),
            tie:sess.tie+(result.winner==='tie'?1:0),
            total:sess.total+1,
            streak:Math.max(sess.streak,result.streak||0)
          }
        });
      })
      .catch(function(e){ self.setState({error:e.message,gameStage:2}); });
  };

  GameApp.prototype._nextRound=function(){
    var doneId=this.state.event?this.state.event.id:null;
    var rem=this.state.events.filter(function(e){ return e.id!==doneId; });
    if(!rem.length){ this.setState({gameStage:0,company:null,event:null}); return; }
    var next=rem[Math.floor(Math.random()*rem.length)];
    var company=null;
    for(var i=0;i<this.state.roster.length;i++){ if(this.state.roster[i].symbol===next.symbol){ company=this.state.roster[i]; break; } }
    if(!company) company={name:next.company,symbol:next.symbol,cap:next.cap,sector:next.sector};
    Speech.stop();
    this.setState({event:next,company:company,humanPred:null,roundResult:null,gameStage:2});
  };

  GameApp.prototype._resetSession=function(){
    var self=this;
    post('/api/game/reset',{}).catch(function(){});
    API('/api/game/scoreboard').then(function(b){ self.setState({scoreboard:b}); }).catch(function(){});
    this.setState({session:{human:0,ai:0,tie:0,total:0,streak:0},gameStage:0,company:null,event:null,humanPred:null,roundResult:null});
  };

  GameApp.prototype._renderSimulation=function(){
    var self=this; var s=this.state;
    if(s.gameStage===0) return h(CompanyPicker,{
      roster:self._rosterForGame(),
      onPick:function(c){ self._pickCompany(c); },
      onBack:function(){ self.setState({phase:'mode'}); },
      onIntro:function(){ Speech.stop(); self.setState({phase:'intro'}); }
    });
    if(s.gameStage===1) return h(EventPicker,{
      events:s.events, company:s.company,
      onPick:function(e){ self._pickEvent(e); },
      onBack:function(){ self.setState({gameStage:0,company:null}); }
    });
    if(s.gameStage===2) return h(PredictionStage,{
      event:s.event,
      onPredict:function(p){ self._submitPrediction(p); },
      onBack:function(){ self.setState({gameStage:1}); }
    });
    if(s.gameStage===3) return h(AIAnalysisStage,{
      event:s.event, humanPrediction:s.humanPred,
      onReveal:function(){ self._revealOutcome(); },
      onBack:function(){ self.setState({gameStage:2,humanPred:null}); }
    });
    if(s.gameStage===4) return h('div',{className:'sf-loading'},h('div',{className:'sf-spin'}),h('p',null,'Processing historical data…'));
    if(s.gameStage===5) return h(OutcomeStage,{
      event:s.event, humanPrediction:s.humanPred, result:s.roundResult,
      onNext:function(){ self._nextRound(); },
      onChangeCompany:function(){ self.setState({gameStage:0,company:null,event:null,humanPred:null,roundResult:null}); },
      onRestart:function(){ self._resetSession(); self.setState({gameStage:0}); }
    });
    return null;
  };

  GameApp.prototype.render=function(){
    var self=this; var s=this.state;

    // Loading
    if(!s.events.length && !s.error) return h('div',{className:'sf-loading'},h('div',{className:'sf-spin'}),h('p',null,'Initialising SignalForge PRO…'));

    // Intro
    if(s.phase==='intro') return h(IntroScreen,{onDone:function(){ self.setState({phase:'mode'}); }});

    // Mode selector
    if(s.phase==='mode') return h('div',{className:s.presMode?'pres-mode':''},
      h(ModeSelector,{onSelect:function(m){ self.setState({mode:m,phase:'simulation',tab:'simulation'}); }, onIntro:function(){ Speech.stop(); self.setState({phase:'intro'}); }}),
      h(AssistantHelper,{judgeMode:false})
    );

    // Walkthrough (after mode selection before main)
    if(s.phase==='simulation') return h('div',{className:s.presMode?'pres-mode':''},
      h('div',{className:'sf-topbar'},
        h('div',{className:'sf-topbar-brand'},
          h('div',{className:'sf-topbar-logo'},icon('signal',14)),
          h('span',{className:'sf-topbar-name'},'SIGNALFORGE PRO'),
          h('span',{className:'sf-topbar-ver'},'7.1')
        ),
        h('div',{className:'sf-topbar-right'},
          h('div',{className:'sf-topbar-status'},
            h('div',{className:'sf-status-dot'}),
            s.mode==='judge'?'Technical Evaluation Mode':'Learning Experience Mode'
          ),
          h('button',{className:'sf-btn sf-btn-sm',onClick:function(){ Speech.stop(); self.setState({phase:'intro'}); }},icon('home',12),' Intro'),
          h('button',{className:'sf-btn sf-btn-sm',onClick:function(){ self.setState({phase:'mode'}); }},icon('arrowLeft',12),' Mode'),
          h('button',{className:'sf-btn sf-btn-sm',onClick:function(){ self.setState({phase:'main',tab:'simulation'}); }},'Skip Walkthrough ',icon('arrowRight',12))
        )
      ),
      h('div',{className:'sf-main'},
        h(WalkthroughScreen,{onDone:function(){ self.setState({phase:'main',tab:'simulation'}); }})
      )
    );

    // Main application
    var judgeMode=s.mode==='judge';
    var chatCtx=s.event?{symbol:s.event.symbol,company:s.event.company,event_id:s.event.id}:{};

    return h('div',{className:s.presMode?'pres-mode':''}, h('div',{className:'sf-shell'},
      // Top bar
      h('div',{className:'sf-topbar'},
        h('div',{className:'sf-topbar-brand'},
          h('div',{className:'sf-topbar-logo'},icon('signal',14)),
          h('span',{className:'sf-topbar-name'},'SIGNALFORGE PRO'),
          h('span',{className:'sf-topbar-ver'},'7.1')
        ),
        h('div',{className:'sf-topbar-nav'},
          NAV_TABS.map(function(tab){
            return h('button',{
              key:tab.id,
              className:'sf-topbar-nav-btn '+(s.tab===tab.id?'sf-active':''),
              onClick:function(){ self.setState({tab:tab.id}); }
            },tab.label);
          })
        ),
        h('div',{className:'sf-topbar-right'},
          h('div',{className:'sf-topbar-status'},
            h('div',{className:'sf-status-dot'}),
            judgeMode?'Technical Evaluation':'Learning Experience'
          ),
          h('button',{className:'sf-btn sf-btn-sm',title:'Back to introduction',onClick:function(){ Speech.stop(); self.setState({phase:'intro'}); }},icon('home',12),' Intro'),
          h('button',{className:'sf-btn sf-btn-sm',title:'Switch mode',onClick:function(){ self.setState({phase:'mode'}); }},icon('grid',12),' Mode'),
          h('button',{className:'sf-btn sf-btn-sm',title:'Restart simulation',onClick:function(){ self._resetSession(); self.setState({tab:'simulation',gameStage:0}); }},icon('reset',12),' Reset'),
          h('button',{className:'sf-btn sf-btn-sm',onClick:function(){ self.setState({presMode:!s.presMode}); },title:'Toggle Presentation Mode (F11)'},icon('maximize',12),' '+(s.presMode?'Normal':'Present'))
        )
      ),
      // Session bar
      h('div',{style:{display:'flex',alignItems:'center',gap:'16px',padding:'8px 24px',background:'var(--sf-bg2)',borderBottom:'1px solid var(--sf-border)',fontSize:'11px',color:'var(--sf-text3)',flexWrap:'wrap'}},
        h('span',null,'Session: '),
        h('span',{style:{color:'var(--sf-blue)'}},icon('user',11),' Human: ',h('strong',null,String(s.session.human))),
        h('span',{style:{color:'var(--sf-cyan)'}},icon('cpu',11),' Model: ',h('strong',null,String(s.session.ai))),
        h('span',null,'Tie: ',h('strong',null,String(s.session.tie))),
        h('span',null,'Events: ',h('strong',null,String(s.session.total))),
        // Quick navigation shortcuts
        s.tab==='simulation' && s.gameStage>0 && h('span',{style:{marginLeft:'4px'}},
          h('button',{className:'sf-btn sf-btn-sm',style:{padding:'3px 8px',fontSize:'10px'},onClick:function(){ self.setState({gameStage:0,company:null,event:null,humanPred:null,roundResult:null}); }},icon('arrowLeft',10),' Companies')
        ),
        h('div',{style:{marginLeft:'auto',display:'flex',gap:'6px',flexWrap:'wrap'}},
          NAV_TABS.map(function(tab){
            return h('button',{key:tab.id,className:'sf-btn sf-btn-sm '+(s.tab===tab.id?'sf-btn-active':''),
              onClick:function(){ self.setState({tab:tab.id}); }},tab.label);
          })
        )
      ),
      // Stage bar (simulation only)
      s.tab==='simulation' && h(StageBar,{stage:s.gameStage}),
      // Main content
      h('div',{className:'sf-main'},
        s.tab==='simulation' && self._renderSimulation(),
        s.tab==='analytics' && h(AnalyticsScreen,{data:s.scoreboard,session:s.session,onReset:function(){ self._resetSession(); }}),
        s.tab==='technical' && h(TechScreen,{modelData:s.modelData}),
        s.tab==='assistant' && h(ChatScreen,{mode:s.mode||'student',context:chatCtx}),
        s.tab==='walkthrough' && h(WalkthroughScreen,{onDone:function(){ self.setState({tab:'simulation'}); }})
      ),
      h(AssistantHelper,{judgeMode:judgeMode}),
      s.error&&h('div',{className:'sf-error-toast'},s.error,h('button',{className:'sf-btn sf-btn-sm sf-btn-ghost',onClick:function(){ self.setState({error:''}); }},icon('x',12)))
    ));
  };

  return GameApp;
}(R.Component));

/* ─── Mount ─────────────────────────────────────────────────────── */
var root=document.getElementById('game-root');
if(root){ window.ReactDOM.render(h(GameApp,null),root); }

})();

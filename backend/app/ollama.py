"""Optional local Ollama client. No cloud APIs or arbitrary user-supplied URLs."""
from __future__ import annotations
import json
import re
import urllib.request
import urllib.error
from .database import get_company, get_holdout
from .inference import infer

OLLAMA_HOST = 'http://127.0.0.1:11434'


def _request(path, payload=None, timeout=10):
    raw = None if payload is None else json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(
        OLLAMA_HOST + path, data=raw,
        headers={'Content-Type': 'application/json'},
        method='POST' if raw else 'GET'
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read(1_200_000))


def status():
    try:
        data = _request('/api/tags', timeout=3)
        names = [m.get('name', '') for m in data.get('models', []) if m.get('name')]
        return {
            'connected': True, 'models': names,
            'defaultModel': names[0] if names else '',
            'hint': 'Local Ollama detected.' if names else 'Ollama running; pull qwen3:4b.'
        }
    except Exception:
        return {'connected': False, 'models': [], 'defaultModel': '',
                'hint': 'Ollama optional. Install and pull qwen3:4b, then retry.'}


def _clean_thinking(raw: str) -> str:
    """Strip thinking monologue from qwen3-style output reliably."""
    # 1. Remove explicit <think>...</think> blocks
    raw = re.sub(r'<think>.*?</think>', '', raw, flags=re.DOTALL).strip()

    # 2. If there's a dangling </think> (no opening tag), everything before it
    #    is the thinking monologue — take only what comes after
    if '</think>' in raw:
        raw = raw.split('</think>')[-1].strip()

    # 3. If model put answer between [ANSWER]...[/ANSWER] tags, extract that
    m = re.search(r'\[ANSWER\](.*?)(?:\[/ANSWER\]|$)', raw, re.DOTALL | re.IGNORECASE)
    if m:
        return m.group(1).strip()

    # 4. Take everything after planning markers like "Example response:", "Final response:"
    planning_markers = [
        r'^example response\s*:',
        r'^final response\s*:',
        r'^let\'s (write|make|formulate)',
        r'^final answer\s*:',
        r'^here\'s the (answer|response)\s*:',
        r'^\*\*answer\*\*\s*:',
        r'^answer\s*:',
    ]
    paragraphs = [p.strip() for p in re.split(r'\n{2,}', raw) if p.strip()]
    for i, para in enumerate(paragraphs):
        low = para.lower()
        for marker in planning_markers:
            if re.match(marker, low):
                rest = re.sub(marker, '', para, flags=re.IGNORECASE).strip()
                if rest:
                    return rest
                if i + 1 < len(paragraphs):
                    return '\n\n'.join(paragraphs[i + 1:])

    # 5. Heuristic: if >65% of lines are meta-commentary, return last paragraph
    meta_patterns = [
        r'^(okay|hmm|wait|first|now|so|but|also|note|since|then|actually|however|therefore|thus|well|right|alright|let|we must|i must|i should|i need)',
        r'^(the user|the question|this is|this means|this seems|must be|should be)',
        r'^(we are|we want|we have|we can|we need|we\'ll|we will)',
        r'^(let me|let\'s|i\'ll|i will|i want|i think|i wonder)',
        r'^(idea:|another|alternatively|but wait|but we|but the|but for)',
    ]
    lines = [l.strip() for l in raw.split('\n') if l.strip()]
    meta_count = sum(
        1 for l in lines if any(re.match(p, l.lower()) for p in meta_patterns)
    )
    if len(lines) > 4 and paragraphs:
        ratio = meta_count / len(lines)
        if ratio > 0.5:
            # Pick the shortest paragraph that is at least 80 chars (actual answer, not a fragment)
            candidates = [p for p in paragraphs if len(p) >= 80]
            if candidates:
                return min(candidates, key=len)
            return paragraphs[-1]

    return raw


def ask_coach(question: str, model: str = '') -> dict:
    """Lightweight Ollama call for the educational coach — no company context required."""
    available = status()
    if not available['connected'] or not available['models']:
        raise ValueError('No local Ollama model available.')

    # Prefer non-thinking models for the coach (clean output without reasoning monologue)
    # Priority: explicit request > llama3 > qwen2.5-coder > any non-qwen3 > default
    models = available['models']
    if model and model in models:
        chosen = model
    else:
        preferred = ['llama3:latest', 'llama3', 'qwen2.5-coder:7b', 'qwen2.5-coder']
        chosen = next((m for m in preferred if m in models), None)
        if not chosen:
            # Avoid qwen3 thinking models if possible
            non_thinking = [m for m in models if 'qwen3' not in m.lower()]
            chosen = non_thinking[0] if non_thinking else models[0]

    system = (
        'You are SignalForge Analyst, a friendly teacher for Indian Class 11-12 students. '
        'Answer in exactly 2-3 sentences using one simple analogy. Be direct and concise.'
    )
    messages = [
        {'role': 'system', 'content': system},
        {'role': 'user', 'content': question[:1800]},
    ]
    response = _request('/api/chat', {
        'model': chosen, 'messages': messages, 'stream': False,
        'options': {'temperature': 0.3, 'num_predict': 300}
    }, timeout=60)
    raw = response.get('message', {}).get('content', '').strip()
    return {'answer': _clean_thinking(raw) or 'No answer returned.', 'model': chosen}


def ask(question, model, context, history):
    available = status()
    if not available['connected'] or not available['models']:
        raise ValueError('No local Ollama model available. The ML dashboard remains functional.')
    chosen = model if model in available['models'] else available['defaultModel']
    symbol = str(context.get('symbol', 'INFY')).upper()
    co = get_company(symbol)
    if not co:
        raise ValueError('Unknown company')
    vec = context.get('scenario') if context.get('mode') == 'twin' else None
    prediction = infer(symbol, vec)
    historical = get_holdout(symbol)
    facts = {
        'company': co['name'], 'market_cap_assignment': co['cap'], 'quarter': '2026-09-30',
        'reported_financials': {k: co['history'][-1].get(k) for k in ['revenue', 'growth', 'margin', 'eps', 'financialSource']},
        'model_prediction': prediction,
        'historical_result': historical if context.get('mode') == 'historical' and context.get('revealed') else 'Not revealed',
        'known_limitations': [
            'Only 6 held-out observations per cap',
            'Quarterly statements not fully independently audited',
            'Mixed banking and industrial profit metrics',
            'Transformer benchmark is not live inference',
            'Scenario sliders are associational, not causal'
        ]
    }
    system = (
        'You are SignalForge, a concise financial ML research assistant. '
        'Write your answer between [ANSWER] and [/ANSWER] tags. '
        'Explain only information in the JSON context. Never invent metrics or investment advice.'
    )
    messages = [{'role': 'system', 'content': system + '\nCONTEXT: ' + json.dumps(facts, default=str)[:14000]}]
    messages.extend(
        {'role': h['role'], 'content': str(h['content'])[:1000]}
        for h in history[-4:] if h.get('role') in ('user', 'assistant')
    )
    messages.append({'role': 'user', 'content': question[:1800]})
    response = _request('/api/chat', {
        'model': chosen, 'messages': messages, 'stream': False,
        'think': False,
        'options': {'temperature': 0.2, 'num_predict': 500}
    }, timeout=90)
    raw = response.get('message', {}).get('content', '').strip()
    return {'answer': _clean_thinking(raw) or 'No answer returned.', 'model': chosen}

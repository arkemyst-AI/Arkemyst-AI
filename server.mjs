import http from 'node:http';
import { createHmac, timingSafeEqual } from 'node:crypto';

const { PAGE_ACCESS_TOKEN, PAGE_ID, APP_SECRET, VERIFY_TOKEN, GRAPH_API_VERSION, PORT = '3000' } = process.env;
for (const [key, value] of Object.entries({ PAGE_ACCESS_TOKEN, PAGE_ID, APP_SECRET, VERIFY_TOKEN, GRAPH_API_VERSION })) {
  if (!value) throw new Error(`Missing environment variable: ${key}`);
}
if (!/^v\d+\.0$/.test(GRAPH_API_VERSION)) throw new Error('Invalid GRAPH_API_VERSION');

// Edit these replies to match your Page's approved information.
function reply(text = '') {
  const value = text.toLowerCase();
  if (/สวัสดี|hello|hi\b/.test(value)) return 'สวัสดีครับ ยินดีต้อนรับสู่ Atlas Link (Thailand) สนใจสอบถามบริการใดครับ';
  if (/ราคา|price/.test(value)) return 'ต้องการสอบถามราคาการตรวจรายการใดครับ กรุณาระบุชื่อรายการ เพื่อให้เจ้าหน้าที่แจ้งราคาปัจจุบันครับ';
  if (/nipt|นิฟ/.test(value)) return 'สนใจสอบถามข้อมูล NIPT ด้านใดครับ เช่น แพ็กเกจ ราคา หรือการเตรียมตัว';
  return 'ได้รับข้อความแล้วครับ กรุณาระบุบริการหรือคำถามที่ต้องการสอบถาม เจ้าหน้าที่จะตรวจสอบและตอบกลับครับ';
}

// Demo deduplication: resets on restart; use durable storage/queue for production.
const seen = new Map();
let queue = Promise.resolve();
async function processBatch(body) {
  for (const entry of body.entry ?? []) {
    if (String(entry.id) !== PAGE_ID) continue;
    for (const event of entry.messaging ?? []) {
      if (!event.sender?.id || event.message?.is_echo || !event.message?.mid) continue;
      const id = event.message.mid;
      if (seen.has(id)) continue;
      seen.set(id, Date.now());
      try {
        const response = await fetch(`https://graph.facebook.com/${GRAPH_API_VERSION}/${PAGE_ID}/messages`, {
          method: 'POST',
          headers: { Authorization: `Bearer ${PAGE_ACCESS_TOKEN}`, 'Content-Type': 'application/json' },
          body: JSON.stringify({ recipient: { id: event.sender.id }, messaging_type: 'RESPONSE', message: { text: reply(event.message.text) } }),
          signal: AbortSignal.timeout(10000)
        });
        if (!response.ok) throw new Error(`Send API HTTP ${response.status}`);
      } catch (error) {
        seen.delete(id);
        // Never log tokens, patient messages, or full webhook bodies.
        console.error(error.message);
      }
    }
  }
  const cutoff = Date.now() - 24 * 60 * 60 * 1000;
  for (const [id, timestamp] of seen) if (timestamp < cutoff) seen.delete(id);
}

http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://localhost');
  if (req.method === 'GET' && url.pathname === '/') { res.end('Messenger bot running'); return; }
  if (url.pathname !== '/webhook') { res.writeHead(404).end(); return; }
  if (req.method === 'GET') {
    if (url.searchParams.get('hub.mode') === 'subscribe' && url.searchParams.get('hub.verify_token') === VERIFY_TOKEN) {
      res.writeHead(200, { 'Content-Type': 'text/plain' }).end(url.searchParams.get('hub.challenge') ?? '');
    } else res.writeHead(403).end();
    return;
  }
  if (req.method !== 'POST') { res.writeHead(405).end(); return; }
  try {
    const chunks = [];
    let size = 0;
    for await (const chunk of req) {
      size += chunk.length;
      if (size > 1024 * 1024) { res.writeHead(413).end(); return; }
      chunks.push(chunk);
    }
    const raw = Buffer.concat(chunks);
    const signature = req.headers['x-hub-signature-256'];
    if (typeof signature !== 'string' || !/^sha256=[a-f0-9]{64}$/.test(signature)) { res.writeHead(403).end(); return; }
    const actual = Buffer.from(signature.slice(7), 'hex');
    const expected = createHmac('sha256', APP_SECRET).update(raw).digest();
    if (!timingSafeEqual(actual, expected)) { res.writeHead(403).end(); return; }
    const body = JSON.parse(raw.toString('utf8'));
    if (body.object !== 'page' || !Array.isArray(body.entry)) { res.writeHead(400).end(); return; }
    res.writeHead(200).end('EVENT_RECEIVED');
    queue = queue.then(() => processBatch(body)).catch(() => console.error('Webhook processing failed'));
  } catch { if (!res.headersSent) res.writeHead(400).end(); }
}).listen(Number(PORT), () => console.log(`Listening on port ${PORT}`));

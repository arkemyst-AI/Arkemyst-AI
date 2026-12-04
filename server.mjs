import http from 'node:http';
import { createHmac, timingSafeEqual } from 'node:crypto';

const {
  PAGE_ACCESS_TOKEN,
  PAGE_ID,
  APP_SECRET,
  VERIFY_TOKEN,
  GRAPH_API_VERSION,
  PORT = '3000'
} = process.env;

// Check environment variables
for (const [key, value] of Object.entries({
  PAGE_ACCESS_TOKEN,
  PAGE_ID,
  APP_SECRET,
  VERIFY_TOKEN,
  GRAPH_API_VERSION
})) {
  if (!value) {
    throw new Error(`Missing environment variable: ${key}`);
  }
}

if (!/^v\d+\.0$/.test(GRAPH_API_VERSION)) {
  throw new Error('Invalid GRAPH_API_VERSION');
}

console.log('[STARTUP] Arkemyst AI');
console.log('[STARTUP] Environment variables loaded');
console.log('[STARTUP] Graph API:', GRAPH_API_VERSION);

// Automatic replies
function reply(text = '') {
  const value = String(text).toLowerCase();

  if (/สวัสดี|hello|hi\b|ສະບາຍດີ/.test(value)) {
    return 'สวัสดีครับ ยินดีต้อนรับสู่ Atlas Link (Thailand) สนใจสอบถามบริการใดครับ';
  }

  if (/ราคา|price|ລາຄາ/.test(value)) {
    return 'ต้องการสอบถามราคาการตรวจรายการใดครับ กรุณาระบุชื่อรายการตรวจ';
  }

  if (/nipt|นิฟ|genome/.test(value)) {
    return 'สนใจสอบถามข้อมูล NIPT Genome Wide ด้านใดครับ เช่น แพ็กเกจ ราคา หรือการเตรียมตัว';
  }

  return 'ได้รับข้อความแล้วครับ กรุณาระบุบริการหรือคำถามที่ต้องการสอบถาม';
}

// Message deduplication
const seen = new Map();
let queue = Promise.resolve();

async function processBatch(body) {
  for (const entry of body.entry ?? []) {

    if (String(entry.id) !== PAGE_ID) {
      console.warn('[WEBHOOK] PAGE_ID mismatch');
      continue;
    }

    for (const event of entry.messaging ?? []) {

      if (
        !event.sender?.id ||
        event.message?.is_echo ||
        !event.message?.mid
      ) {
        continue;
      }

      const id = event.message.mid;

      if (seen.has(id)) continue;

      seen.set(id, Date.now());

      console.log('[MESSENGER] Message received');

      try {
        const response = await fetch(
          `https://graph.facebook.com/${GRAPH_API_VERSION}/${PAGE_ID}/messages`,
          {
            method: 'POST',
            headers: {
              Authorization: `Bearer ${PAGE_ACCESS_TOKEN}`,
              'Content-Type': 'application/json'
            },
            body: JSON.stringify({
              recipient: {
                id: event.sender.id
              },
              messaging_type: 'RESPONSE',
              message: {
                text: reply(event.message.text)
              }
            }),
            signal: AbortSignal.timeout(10000)
          }
        );

        if (!response.ok) {
          const result = await response.json().catch(() => ({}));

          console.error('[SEND API] HTTP:', response.status);
          console.error('[SEND API] Error code:', result.error?.code ?? 'Unknown');
          console.error('[SEND API] Subcode:', result.error?.error_subcode ?? 'None');

          seen.delete(id);
          continue;
        }

        console.log('[SEND API] Reply sent successfully');

      } catch {
        seen.delete(id);
        console.error('[SEND API] Request failed');
      }
    }
  }

  const cutoff = Date.now() - 86400000;

  for (const [id, timestamp] of seen) {
    if (timestamp < cutoff) seen.delete(id);
  }
}

// Webhook server
http.createServer(async (req, res) => {

  const url = new URL(req.url, 'http://localhost');

  console.log('[HTTP]', req.method, url.pathname);

  if (req.method === 'GET' && url.pathname === '/') {
    res.writeHead(200).end('Arkemyst AI Messenger Bot Running');
    return;
  }

  if (url.pathname !== '/webhook') {
    res.writeHead(404).end();
    return;
  }

  // Meta webhook verification
  if (req.method === 'GET') {

    const mode = url.searchParams.get('hub.mode');
    const token = url.searchParams.get('hub.verify_token');
    const challenge = url.searchParams.get('hub.challenge');

    if (mode === 'subscribe' && token === VERIFY_TOKEN) {

      console.log('[VERIFY] SUCCESS');

      res.writeHead(200, {
        'Content-Type': 'text/plain'
      }).end(challenge ?? '');

    } else {

      console.error('[VERIFY] FAILED: Invalid mode or verify token');
      res.writeHead(403).end('Verification failed');

    }

    return;
  }

  if (req.method !== 'POST') {
    res.writeHead(405).end();
    return;
  }

  try {

    const chunks = [];
    let size = 0;

    for await (const chunk of req) {

      size += chunk.length;

      if (size > 1024 * 1024) {
        res.writeHead(413).end();
        return;
      }

      chunks.push(chunk);
    }

    const raw = Buffer.concat(chunks);

    console.log('[WEBHOOK] POST received');

    const signature = req.headers['x-hub-signature-256'];

    // Diagnostic 1: Missing signature
    if (typeof signature !== 'string') {

      console.error('[403] SIGNATURE_MISSING');

      res.writeHead(403).end('Missing signature');
      return;
    }

    // Diagnostic 2: Invalid signature format
    if (!/^sha256=[a-f0-9]{64}$/.test(signature)) {

      console.error('[403] SIGNATURE_FORMAT_INVALID');

      res.writeHead(403).end('Invalid signature format');
      return;
    }

    // Diagnostic 3: Signature mismatch
    const actual = Buffer.from(signature.slice(7), 'hex');

    const expected = createHmac('sha256', APP_SECRET)
      .update(raw)
      .digest();

    if (!timingSafeEqual(actual, expected)) {

      console.error('[403] SIGNATURE_MISMATCH');
      console.error('[403] Check APP_SECRET and webhook signature');

      res.writeHead(403).end('Signature mismatch');
      return;
    }

    console.log('[SECURITY] Signature verified successfully');

    const body = JSON.parse(raw.toString('utf8'));

    if (body.object !== 'page' || !Array.isArray(body.entry)) {

      console.error('[400] Invalid webhook payload');

      res.writeHead(400).end('Invalid payload');
      return;
    }

    res.writeHead(200).end('EVENT_RECEIVED');

    console.log('[200] WEBHOOK_ACCEPTED');

    queue = queue
      .then(() => processBatch(body))
      .catch(() => console.error('[WEBHOOK] Processing failed'));

  } catch {

    console.error('[WEBHOOK] Invalid request or JSON');

    if (!res.headersSent) {
      res.writeHead(400).end('Bad request');
    }
  }

}).listen(Number(PORT), () => {

  console.log(`[STARTUP] Listening on port ${PORT}`);
  console.log('[STARTUP] Arkemyst AI is ready');

});

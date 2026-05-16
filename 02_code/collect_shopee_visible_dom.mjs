import fs from 'node:fs'
import path from 'node:path'

const ROOT = process.cwd()
const CDP_HTTP = process.env.CDP_HTTP || 'http://172.25.176.1:9223'
const COMMENTS_CSV = path.join(ROOT, '01_outputs/final_datasets/BHOB_raw_comments_reviews_template.csv')
const EVIDENCE_DIR = path.join(ROOT, '05_intermediate_evidence/shopee_visible')

const TARGETS = [
  { brand: 'BHOB', account: 'bumiherbs.oditibali', shopUrl: 'https://shopee.co.id/bumiherbs.oditibali', maxProducts: 22, targetReviews: 100 },
  { brand: 'Sensatia Botanicals', account: 'sensatiabotanicals', shopUrl: 'https://shopee.co.id/sensatiabotanicals', maxProducts: 18, targetReviews: 250 },
  { brand: 'Utama Spice', account: 'utamaspiceofficial', shopUrl: 'https://shopee.co.id/utamaspiceofficial', maxProducts: 18, targetReviews: 250 },
  { brand: 'The Body Shop Indonesia', account: 'thebodyshopofficial', shopUrl: 'https://shopee.co.id/thebodyshopofficial', maxProducts: 18, targetReviews: 250 },
]

const COMMENTS_COLUMNS = [
  'record_type', 'brand', 'platform', 'account', 'source_url', 'product_url', 'review_url',
  'source_post_url', 'product_or_post', 'date', 'date_quality', 'rating', 'text',
  'text_completeness', 'themes', 'primary_theme', 'secondary_theme', 'sentiment',
  'purchase_stage', 'trust_signal', 'purchase_signal', 'emotional_signal', 'complaint_type',
  'observed_fact_notes', 'interpretation_notes',
]

const SLOW_MS = Number(process.env.SHOPEE_SLOW_MS || 1200)
const MAX_PRODUCTS_PER_BRAND = Number(process.env.MAX_PRODUCTS_PER_BRAND || 0)
const MAX_REVIEWS_PER_BRAND = Number(process.env.MAX_REVIEWS_PER_BRAND || 0)
const MAX_REVIEWS_PER_PRODUCT = Number(process.env.MAX_REVIEWS_PER_PRODUCT || 15)
const PRODUCT_OFFSET = Number(process.env.PRODUCT_OFFSET || 0)
const ONLY_BRAND = process.env.ONLY_BRAND || ''
const DRY_RUN = process.env.DRY_RUN === '1'
const RESUME_BRAND_INDEX = Number(process.env.RESUME_BRAND_INDEX || 0)
const PRODUCTS_FILE = process.env.PRODUCTS_FILE || ''

function sleep(ms) {
  return new Promise(resolve => setTimeout(resolve, ms))
}

function csvEscape(value) {
  const text = value == null ? '' : String(value)
  return /[",\n\r]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text
}

function csvLine(columns, row) {
  return columns.map(column => csvEscape(row[column] ?? '')).join(',')
}

function appendRows(csvPath, columns, rows) {
  if (!rows.length || DRY_RUN) return
  fs.appendFileSync(csvPath, `${rows.map(row => csvLine(columns, row)).join('\n')}\n`, 'utf8')
}

function parseCsvLine(line) {
  const cells = []
  let cell = ''
  let quoted = false
  for (let i = 0; i < line.length; i += 1) {
    const char = line[i]
    if (quoted) {
      if (char === '"' && line[i + 1] === '"') {
        cell += '"'
        i += 1
      } else if (char === '"') quoted = false
      else cell += char
    } else if (char === '"') quoted = true
    else if (char === ',') {
      cells.push(cell)
      cell = ''
    } else cell += char
  }
  cells.push(cell)
  return cells
}

function existingReviewSignatures(csvPath) {
  const text = fs.existsSync(csvPath) ? fs.readFileSync(csvPath, 'utf8') : ''
  const header = parseCsvLine(text.split(/\r?\n/, 1)[0] || '')
  const platformIdx = header.indexOf('platform')
  const productIdx = header.indexOf('product_url')
  const textIdx = header.indexOf('text')
  const signatures = new Set()
  for (const line of text.split(/\r?\n/)) {
    if (!line.startsWith('marketplace_review,')) continue
    const row = parseCsvLine(line)
    if (platformIdx >= 0 && row[platformIdx] !== 'Shopee') continue
    signatures.add(`${normalizeShopeeUrl(row[productIdx] || '')}|${normalizeText(row[textIdx] || '')}`)
  }
  return signatures
}

function normalizeText(value) {
  return String(value || '').replace(/\u00a0/g, ' ').replace(/[ \t]+/g, ' ').replace(/\n{3,}/g, '\n\n').trim()
}

function normalizeShopeeUrl(url) {
  return String(url || '').split('?')[0].replace(/\/?$/, '')
}

function dateQuality(date) {
  const text = normalizeText(date)
  if (!text || text === 'not visible') return 'not_visible'
  if (/\b\d{4}-\d{2}-\d{2}(?:\s+\d{1,2}:\d{2})?\b/.test(text) || /\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b/.test(text)) return 'exact_visible'
  if (/\b\d+\s*(?:seconds?|minutes?|hours?|days?|weeks?|months?|years?|hari|minggu|bulan|tahun)\b/i.test(text)) return 'relative_visible'
  return 'not_visible'
}

function classifyReview(text, rating) {
  const t = normalizeText(text).toLowerCase()
  const has = (...words) => words.some(word => t.includes(word))
  const themes = []
  const add = theme => { if (!themes.includes(theme)) themes.push(theme) }

  if (has('packing', 'packaging', 'pengiriman', 'delivery', 'kirim', 'cepat', 'lama', 'kurir', 'bubble', 'aman', 'rapi')) add('shipping_packaging')
  if (has('efektif', 'works', 'cocok', 'hasil', 'mencerahkan', 'melembabkan', 'jerawat', 'bersih', 'halus', 'ampuh')) add('effectiveness')
  if (has('repurchase', 'reorder', 'beli lagi', 'langganan', 'repeat', 'lagi')) add('repeat_purchase')
  if (has('wangi', 'aroma', 'harum', 'bau', 'scent', 'tekstur', 'lembut', 'segar')) add('sensory_language')
  if (has('suka', 'love', 'bagus', 'mantap', 'senang', 'puas', 'kecewa', 'sedih')) add('emotional_language')
  if (has('sensitive', 'sensitif', 'aman', 'iritasi', 'gatal', 'cocok', 'kulit', 'jerawat', 'alergi')) add('safety_skin_sensitivity')
  if (has('natural', 'herbal', 'ingredient', 'bahan', 'bpom', 'halal', 'vegan', 'cruelty')) add('ingredient_trust')
  if (has('ori', 'original', 'asli', 'authentic', 'palsu')) add('original_product_trust')
  if (has('mahal', 'murah', 'harga', 'worth', 'value', 'diskon', 'promo', 'sale', 'cashback', 'gratis')) add('price_value')
  if (has('seller', 'admin', 'respon', 'respons', 'chat', 'balas')) add('seller_responsiveness')
  if (has('expired', 'expiry', 'ed ', 'kadaluarsa', 'tanggal')) add('expiry_date_trust')
  if (has('recommended', 'rekomendasi', 'recommend')) add('recommendation_behavior')
  if (has('gift', 'hadiah', 'hampers', 'bundle', 'paket')) add('gift_bundle_value')
  if (has('stok', 'stock', 'restock', 'available', 'habis', 'toko')) add('availability_access')
  if (has('cocok untuk', 'untuk kulit', 'buat anak', 'keluarga', 'suami', 'istri', 'mama', 'anak')) add('product_suitability')
  if (has('rusak', 'pecah', 'bocor', 'tumpah', 'damage')) add('complaint_damage')
  if (has('lama', 'telat', 'late', 'lambat')) add('complaint_late_delivery')
  if (has('salah', 'beda', 'tidak sesuai', 'mismatch')) add('complaint_mismatch')
  if (has('mahal')) add('complaint_price')
  if (!themes.length && has('sampai', 'diterima', 'terima')) add('neutral_delivery_confirmation')
  if (has('mau beli', 'pengen', 'ingin', 'will buy')) add('purchase_intent')
  if (has('puas', 'bagus', 'mantap', 'suka')) add('post_purchase_satisfaction')
  if (has('repurchase', 'reorder', 'langganan', 'beli lagi')) add('loyalty/reorder')
  if (has('ragu', 'takut', 'khawatir', 'skeptical')) add('skepticism')
  if (has('aman', 'asli', 'ori', 'bpom', 'halal')) add('trust_reassurance')
  if (has('keluarga', 'anak', 'suami', 'istri', 'mama', 'ibu')) add('family_use')
  if (has('premium', 'mahal tapi', 'worth it')) add('premium_perception')

  let primary = themes[0] || 'general_marketplace_feedback'
  let secondary = themes.find(theme => theme !== primary) || ''
  let sentiment = 'neutral'
  if (has('kecewa', 'rusak', 'bocor', 'lama', 'tidak sesuai', 'mahal', 'palsu', 'bad', 'jelek')) sentiment = 'mixed'
  if (has('bagus', 'mantap', 'puas', 'suka', 'love', 'recommended', 'cepat', 'aman') && sentiment !== 'mixed') sentiment = 'positive'
  if (/^[12](?:\.0)?$/.test(String(rating || ''))) sentiment = 'mixed'

  let complaint = ''
  if (themes.includes('complaint_damage')) complaint = 'complaint_damage'
  else if (themes.includes('complaint_late_delivery')) complaint = 'complaint_late_delivery'
  else if (themes.includes('complaint_mismatch')) complaint = 'complaint_mismatch'
  else if (themes.includes('complaint_price')) complaint = 'complaint_price'

  return {
    themes: themes.join('; ') || primary,
    primary,
    secondary,
    sentiment,
    purchaseStage: 'post_purchase',
    trustSignal: themes.filter(theme => ['ingredient_trust', 'original_product_trust', 'expiry_date_trust', 'trust_reassurance', 'safety_skin_sensitivity'].includes(theme)).join('; '),
    purchaseSignal: themes.filter(theme => ['repeat_purchase', 'recommendation_behavior', 'purchase_intent', 'loyalty/reorder'].includes(theme)).join('; '),
    emotionalSignal: themes.includes('emotional_language') ? 'visible emotional language' : '',
    complaint,
  }
}

class CDPClient {
  constructor(wsUrl) { this.wsUrl = wsUrl; this.nextId = 1; this.pending = new Map() }
  connect() {
    return new Promise((resolve, reject) => {
      this.ws = new WebSocket(this.wsUrl)
      this.ws.onopen = () => resolve()
      this.ws.onerror = event => reject(new Error(`WebSocket error: ${event.message || 'unknown'}`))
      this.ws.onmessage = event => {
        const message = JSON.parse(event.data)
        if (!message.id) return
        const pending = this.pending.get(message.id)
        if (!pending) return
        this.pending.delete(message.id)
        if (message.error) pending.reject(new Error(message.error.message || JSON.stringify(message.error)))
        else pending.resolve(message.result)
      }
    })
  }
  send(method, params = {}) {
    const id = this.nextId++
    this.ws.send(JSON.stringify({ id, method, params }))
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject })
      setTimeout(() => {
        if (this.pending.has(id)) {
          this.pending.delete(id)
          reject(new Error(`CDP timeout: ${method}`))
        }
      }, Number(process.env.CDP_METHOD_TIMEOUT_MS || 45000))
    })
  }
  close() {
    for (const pending of this.pending.values()) pending.reject(new Error('CDP client closed'))
    this.pending.clear()
    if (this.ws && this.ws.readyState === WebSocket.OPEN) this.ws.close()
  }
}

async function getPageWebSocket() {
  const pages = await fetch(`${CDP_HTTP}/json/list`).then(res => res.json())
  const page = pages.find(item => item.type === 'page')
  if (!page) throw new Error('No Chrome page target available through CDP.')
  return page.webSocketDebuggerUrl.replace(/^ws:\/\/[^/]+/, CDP_HTTP.replace(/^http/, 'ws').replace(/\/$/, ''))
}

async function evaluate(client, expression) {
  const result = await client.send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })
  if (result.exceptionDetails) {
    const details = result.exceptionDetails
    throw new Error(details.exception?.description || details.exception?.value || details.text || 'Runtime evaluation failed')
  }
  return result.result.value
}

async function navigate(client, url) {
  await client.send('Runtime.evaluate', {
    expression: `(() => { setTimeout(() => { window.location.href = ${JSON.stringify(url)} }, 0); return true })()`,
    awaitPromise: false,
    returnByValue: true,
  })
  await sleep(Number(process.env.SHOPEE_NAV_WAIT_MS || 14000))
}

async function recoverIfCaptcha(client) {
  const status = await evaluate(client, String.raw`(() => {
    const body = document.body?.innerText || '';
    return { captcha: /verify to continue|slide to complete|captcha/i.test(body), url: location.href, title: document.title };
  })()`)
  return status
}

async function collectShopProductLinks(client, target) {
  await navigate(client, `${target.shopUrl}#product_list`)
  const status = await recoverIfCaptcha(client)
  if (status.captcha) return { links: [], status }

  await evaluate(client, String.raw`(() => {
    const allProducts = [...document.querySelectorAll('a[href]')]
      .find(el => /product_list/i.test(el.getAttribute('href') || '') || /^\s*(all products|semua produk)\s*$/i.test(el.innerText || el.textContent || ''));
    if (allProducts) allProducts.click();
    return true;
  })()`)
  await sleep(2200)

  const seen = new Map()
  for (let i = 0; i < 48 && seen.size < (MAX_PRODUCTS_PER_BRAND || target.maxProducts); i += 1) {
    if (i > 0) {
      await evaluate(client, '(() => { window.scrollBy(0, Math.floor(window.innerHeight * 0.85)); return true })()')
      await sleep(Math.max(500, Math.floor(SLOW_MS / 2)))
    }
    const rows = await evaluate(client, String.raw`(() => {
      const clean = value => String(value || '').replace(/\u00a0/g, ' ').replace(/[ \t]+/g, ' ').trim();
      return [...document.querySelectorAll('a[href]')].map(a => {
        const href = new URL(a.getAttribute('href'), location.origin).href.split('?')[0].replace(/\/?$/, '');
        const text = clean(a.innerText || a.textContent || '');
        return { href, text: text.slice(0, 260) };
      }).filter(row => /-i\.\d+\.\d+/.test(row.href));
    })()`)
    for (const row of rows) if (!seen.has(row.href)) seen.set(row.href, row)
  }

  if (!seen.size) {
    await sleep(5000)
    const rows = await evaluate(client, String.raw`(() => {
      const clean = value => String(value || '').replace(/\u00a0/g, ' ').replace(/[ \t]+/g, ' ').trim();
      return [...document.querySelectorAll('a[href]')].map(a => {
        const href = new URL(a.getAttribute('href'), location.origin).href.split('?')[0].replace(/\/?$/, '');
        const text = clean(a.innerText || a.textContent || '');
        return { href, text: text.slice(0, 260) };
      }).filter(row => /-i\.\d+\.\d+/.test(row.href));
    })()`)
    for (const row of rows) if (!seen.has(row.href)) seen.set(row.href, row)
  }

  if (!seen.size) {
    await client.send('Page.reload', { ignoreCache: false })
    await sleep(7000)
    await evaluate(client, String.raw`(() => {
      const allProducts = [...document.querySelectorAll('a[href]')]
        .find(el => /product_list/i.test(el.getAttribute('href') || '') || /^\s*(all products|semua produk)\s*$/i.test(el.innerText || el.textContent || ''));
      if (allProducts) allProducts.click();
      return true;
    })()`)
    await sleep(2200)
    for (let i = 0; i < 36 && seen.size < (MAX_PRODUCTS_PER_BRAND || target.maxProducts); i += 1) {
      if (i > 0) {
        await evaluate(client, '(() => { window.scrollBy(0, Math.floor(window.innerHeight * 0.85)); return true })()')
        await sleep(Math.max(500, Math.floor(SLOW_MS / 2)))
      }
      const rows = await evaluate(client, String.raw`(() => {
        const clean = value => String(value || '').replace(/\u00a0/g, ' ').replace(/[ \t]+/g, ' ').trim();
        return [...document.querySelectorAll('a[href]')].map(a => {
          const href = new URL(a.getAttribute('href'), location.origin).href.split('?')[0].replace(/\/?$/, '');
          const text = clean(a.innerText || a.textContent || '');
          return { href, text: text.slice(0, 260) };
        }).filter(row => /-i\.\d+\.\d+/.test(row.href));
      })()`)
      for (const row of rows) if (!seen.has(row.href)) seen.set(row.href, row)
    }
  }

  return { links: [...seen.values()].slice(0, MAX_PRODUCTS_PER_BRAND || target.maxProducts), status }
}

function parseReviewPanelText(panelText) {
  const lines = normalizeText(panelText).split(/\n+/).map(normalizeText).filter(Boolean)
  const reviews = []
  const control = /^(Product Ratings|Penilaian Produk|All|With comments|With Media|5 star|4 star|3 star|2 star|1 star|View More|See More|Load More|Seller Response|Helpful\??|Report|Like)$/i
  const dateRegex = /^(?:\d{4}-\d{2}-\d{2}(?:\s+\d{1,2}:\d{2})?(?:\s*\|\s*(?:Variation|Variasi):\s*.+)?|\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\d+\s+(?:days?|weeks?|months?|years?|hari|minggu|bulan|tahun)\s+ago)$/i
  const variationRegex = /^(?:Variation|Variasi):/i
  let current = null
  let ignoringSellerResponse = false

  for (let i = 0; i < lines.length; i += 1) {
    const line = lines[i]
    if (control.test(line)) {
      if (/^Helpful\??$/i.test(line)) ignoringSellerResponse = false
      continue
    }
    if (/^\d+(?:\.\d+)?\s+out of 5$/i.test(line) || /^\d+(?:\.\d+)?$/.test(line)) continue
    if (dateRegex.test(line)) {
      if (current && current.textParts.length) reviews.push(current)
      const [visibleDate, variation] = line.split(/\s*\|\s*/)
      current = { date: visibleDate || line, rating: '', variation: variation || '', textParts: [], media: false }
      ignoringSellerResponse = false
      continue
    }
    if (!current) continue
    if (/^(?:Seller'?s Response|Seller Response|Balasan Penjual)\s*:/i.test(line)) {
      ignoringSellerResponse = true
      continue
    }
    if (ignoringSellerResponse) continue
    if (variationRegex.test(line)) {
      current.variation = line
      continue
    }
    if (/^(?:image|video|photo)s?$/i.test(line) || /review includes/i.test(line)) {
      current.media = true
      continue
    }
    if (/^\d+$/.test(line) && line.length < 4) continue
    if (line.length < 2) continue
    if (/^[A-Za-z0-9_.-]{2,40}$/.test(line) && !/[aeiouAEIOU]{2,}/.test(line)) continue
    current.textParts.push(line)
  }
  if (current && current.textParts.length) reviews.push(current)

  const cleanReviewBody = text => normalizeText(text)
    .replace(/(?:^|\s+)\d{1,2}:\d{2}(?:\s+[A-Za-z0-9_.-]*\*{2,}[A-Za-z0-9_.-]*|\s+[A-Za-z0-9_.-]{2,40})?(?:\s+Repeat Purchase)?\s*$/gi, '')
    .replace(/(?:^|\s+)\d{1,2}:\d{2}\s*$/g, '')
    .replace(/\s+\b[A-Za-z0-9_.-]*\*{2,}[A-Za-z0-9_.-]*\b$/g, '')
    .replace(/\s+[A-Za-z][A-Za-z0-9_.-]{4,35}(?:\s+Repeat Purchase)?$/g, match => /[0-9_.]/.test(match) ? '' : match)
    .trim()

  return reviews.map(review => ({
    date: review.date || 'not visible',
    rating: review.rating,
    variation: review.variation,
    text: cleanReviewBody(review.textParts.join(' ')),
    media: review.media,
  })).filter(review => review.text.length >= 2 && review.text.length <= 1200 && !/^[A-Za-z0-9_.-]*\*{2,}[A-Za-z0-9_.-]*$/.test(review.text) && !/Shopee Privacy Policy|Customer Service|Country & Region|About Shopee|Seller Centre|Flash Deals|FROM THE SAME SHOP|YOU MAY ALSO LIKE/i.test(review.text))
}

async function extractProductSnapshot(client) {
  return evaluate(client, String.raw`(() => {
    const clean = value => String(value || '').replace(/\u00a0/g, ' ').replace(/[ \t]+/g, ' ').trim();
    const body = document.body?.innerText || '';
    const cleanBody = clean(body);
    const productName = clean((document.querySelector('h1') || {}).innerText || document.title.replace(/\s*\|\s*Shopee.*$/i, ''));
    const ratingText = (body.match(/(?:No Ratings Yet|\d+(?:\.\d+)?\s*(?:Ratings?|rating|Penilaian)|\d+(?:\.\d+)?\s*out of 5)/i) || [''])[0];
    const soldText = (body.match(/(?:\d+(?:[.,]\d+)?[Kk]?\s*Sold|\d+(?:[.,]\d+)?[Kk]?\s*Terjual|\d+\s*sold)/i) || [''])[0];
    const sections = [...document.querySelectorAll('section, div')].map(el => {
      const text = clean(el.innerText || '');
      const cls = typeof el.className === 'string' ? el.className : '';
      return { cls, text };
    }).filter(row => row.text.length > 40 && /Product Ratings|Penilaian Produk|With comments|Variation:|Variasi:|\b\d{4}-\d{2}-\d{2}\b/i.test(row.text));
    const best = sections.sort((a, b) => {
      const score = text => (text.match(/\b\d{4}-\d{2}-\d{2}\b/g) || []).length + (/Product Ratings|Penilaian Produk/i.test(text) ? 10 : 0);
      return score(b.text) - score(a.text);
    })[0];
    const ratingIndex = cleanBody.search(/Product Ratings|Penilaian Produk/i);
    const lowerIndexes = ['FROM THE SAME SHOP', 'DARI TOKO YANG SAMA', 'YOU MAY ALSO LIKE', 'KAMU MUNGKIN JUGA SUKA']
      .map(label => cleanBody.indexOf(label, Math.max(0, ratingIndex)))
      .filter(index => index > ratingIndex);
    const boundedPanelText = ratingIndex >= 0
      ? cleanBody.slice(ratingIndex, lowerIndexes.length ? Math.min(...lowerIndexes) : ratingIndex + 10000)
      : '';
    return {
      url: location.href.split('?')[0],
      productName: productName.slice(0, 220),
      ratingText,
      soldText,
      noRatings: /No Ratings Yet/i.test(body),
      panelText: boundedPanelText || (best ? best.text.slice(0, 10000) : ''),
      panelClass: best ? best.cls : '',
      bodySignals: {
        hasRatingsPanel: /Product Ratings|Penilaian Produk/i.test(body),
        hasDates: /\b\d{4}-\d{2}-\d{2}\b/.test(body),
      },
    };
  })()`)
}

async function clickReviewPage(client, pageNumber) {
  return evaluate(client, String.raw`((pageNumber) => {
    const clean = value => String(value || '').replace(/\u00a0/g, ' ').replace(/[ \t]+/g, ' ').trim();
    const visible = el => {
      const style = getComputedStyle(el);
      const rect = el.getBoundingClientRect();
      return style.visibility !== 'hidden' && style.display !== 'none' && rect.width > 0 && rect.height > 0;
    };
    const textOf = el => clean(el.innerText || el.textContent || '');
    const absoluteTop = el => el.getBoundingClientRect().top + window.scrollY;
    const headingTops = [...document.querySelectorAll('section, div, h2, h3')]
      .filter(el => visible(el) && /^(?:Product Ratings|Penilaian Produk)$/i.test(textOf(el)))
      .map(absoluteTop);
    if (!headingTops.length) return false;
    const lowerTops = [...document.querySelectorAll('section, div, h2, h3')]
      .filter(el => visible(el) && /^(?:FROM THE SAME SHOP|DARI TOKO YANG SAMA)$/i.test(textOf(el)))
      .map(absoluteTop);
    const top = Math.min(...headingTops);
    const bottom = lowerTops.length ? Math.min(...lowerTops) : document.body.scrollHeight;
    const candidates = [...document.querySelectorAll('button, [role="button"], a, div')]
      .filter(el => visible(el) && textOf(el) === String(pageNumber))
      .filter(el => absoluteTop(el) > top && absoluteTop(el) < bottom)
      .filter(el => !(el.disabled || el.getAttribute('aria-disabled') === 'true' || /disabled/i.test(String(el.className || ''))));
    const button = candidates.sort((a, b) => {
      const ar = a.getBoundingClientRect();
      const br = b.getBoundingClientRect();
      return (ar.width * ar.height) - (br.width * br.height);
    })[0];
    if (!button) return false;
    button.scrollIntoView({ block: 'center' });
    button.click();
    return true;
  })(${JSON.stringify(pageNumber)})`)
}

async function collectProductReviews(client, target, product) {
  await navigate(client, product.href)
  const status = await recoverIfCaptcha(client)
  if (status.captcha) return { status, productInfo: { productName: product.text || product.href }, reviews: [] }

  for (let i = 0; i < 10; i += 1) {
    await evaluate(client, '(() => { window.scrollBy(0, Math.floor(window.innerHeight * 0.85)); return true })()')
    await sleep(700)
  }

  for (let i = 0; i < 3; i += 1) {
    const clicked = await evaluate(client, String.raw`(() => {
      const buttons = [...document.querySelectorAll('button, [role="button"], div')];
      const btn = buttons.find(el => /view more|see more|load more|lihat lainnya|tampilkan lebih/i.test(el.innerText || el.textContent || ''));
      if (!btn) return false;
      btn.scrollIntoView({ block: 'center' });
      btn.click();
      return true;
    })()`)
    if (!clicked) break
    await sleep(1200)
  }

  let raw = await extractProductSnapshot(client)
  const reviewMap = new Map()
  const maxPages = Math.max(1, Math.ceil(MAX_REVIEWS_PER_PRODUCT / 5) + 1)

  for (let page = 1; page <= maxPages && reviewMap.size < MAX_REVIEWS_PER_PRODUCT; page += 1) {
    raw = await extractProductSnapshot(client)
    for (const review of parseReviewPanelText(raw.panelText)) {
      const signature = `${review.date}|${normalizeText(review.text)}`
      if (!reviewMap.has(signature)) reviewMap.set(signature, review)
    }
    if (reviewMap.size >= MAX_REVIEWS_PER_PRODUCT) break
    const clicked = await clickReviewPage(client, page + 1)
    if (!clicked) break
    await sleep(1800)
  }

  return {
    status,
    productInfo: raw,
    reviews: [...reviewMap.values()].slice(0, MAX_REVIEWS_PER_PRODUCT),
  }
}

function rowFromReview(target, product, productInfo, review) {
  const rating = review.rating || ''
  const coded = classifyReview(review.text, rating)
  const productName = productInfo.productName || product.text || product.href
  const notes = [
    'Visible public Shopee product-review text collected through normal browser-rendered UI.',
    review.variation ? `Visible variation: ${review.variation}.` : '',
    review.media ? 'Review includes visible buyer image/video, not downloaded.' : '',
    productInfo.ratingText ? `Product rating/sold text visible: ${productInfo.ratingText}${productInfo.soldText ? `; ${productInfo.soldText}` : ''}.` : '',
  ].filter(Boolean).join(' ')
  return {
    record_type: 'marketplace_review',
    brand: target.brand,
    platform: 'Shopee',
    account: target.account,
    source_url: target.shopUrl,
    product_url: normalizeShopeeUrl(product.href),
    review_url: '',
    source_post_url: '',
    product_or_post: productName,
    date: review.date || 'not visible',
    date_quality: dateQuality(review.date),
    rating,
    text: review.text,
    text_completeness: 'full_visible',
    themes: coded.themes,
    primary_theme: coded.primary,
    secondary_theme: coded.secondary,
    sentiment: coded.sentiment,
    purchase_stage: coded.purchaseStage,
    trust_signal: coded.trustSignal,
    purchase_signal: coded.purchaseSignal,
    emotional_signal: coded.emotionalSignal,
    complaint_type: coded.complaint,
    observed_fact_notes: notes,
    interpretation_notes: 'Theme and sentiment coded from visible Shopee review text only; buyer identity was not stored.',
  }
}

async function main() {
  fs.mkdirSync(EVIDENCE_DIR, { recursive: true })
  const wsUrl = await getPageWebSocket()
  const client = new CDPClient(wsUrl)
  await client.connect()
  await client.send('Page.enable')
  await client.send('Runtime.enable')

  const existing = existingReviewSignatures(COMMENTS_CSV)
  const newSigs = new Set()
  const profileSummaries = []
  const productSummaries = []
  const appendedRows = []
  let captchaBlocked = false

  const targets = TARGETS
    .filter((_, idx) => idx >= RESUME_BRAND_INDEX)
    .filter(target => !ONLY_BRAND || target.account === ONLY_BRAND || target.brand === ONLY_BRAND)

  const productOverrides = PRODUCTS_FILE && fs.existsSync(PRODUCTS_FILE)
    ? JSON.parse(fs.readFileSync(PRODUCTS_FILE, 'utf8'))
    : null

  for (const target of targets) {
    const limit = MAX_REVIEWS_PER_BRAND || target.targetReviews
    const overrideLinks = productOverrides?.[target.account] || productOverrides?.[target.brand]
    const shopResultRaw = overrideLinks
      ? { links: overrideLinks.map(item => typeof item === 'string' ? { href: normalizeShopeeUrl(item), text: '' } : { href: normalizeShopeeUrl(item.href), text: item.text || '' }), status: { captcha: false, url: target.shopUrl, title: 'loaded from PRODUCTS_FILE' } }
      : await collectShopProductLinks(client, target)
    const shopResult = {
      ...shopResultRaw,
      links: shopResultRaw.links.slice(PRODUCT_OFFSET, PRODUCT_OFFSET + (MAX_PRODUCTS_PER_BRAND || target.maxProducts)),
    }
    profileSummaries.push({ brand: target.brand, account: target.account, productLinks: shopResult.links.length, status: shopResult.status })
    if (shopResult.status.captcha) {
      captchaBlocked = true
      console.warn(`captcha ${target.account}`)
      break
    }

    let brandRows = 0
    for (const product of shopResult.links) {
      if (brandRows >= limit) break
      const result = await collectProductReviews(client, target, product)
      productSummaries.push({
        brand: target.brand,
        account: target.account,
        productUrl: product.href,
        productName: result.productInfo.productName || product.text,
        ratingText: result.productInfo.ratingText || '',
        soldText: result.productInfo.soldText || '',
        noRatings: Boolean(result.productInfo.noRatings),
        reviewsVisible: result.reviews.length,
        status: result.status,
      })
      if (result.status.captcha) {
        captchaBlocked = true
        console.warn(`captcha ${target.account} ${product.href}`)
        break
      }

      const rows = []
      for (const review of result.reviews) {
        const row = rowFromReview(target, product, result.productInfo, review)
        const sig = `${row.product_url}|${normalizeText(row.text)}`
        if (existing.has(sig) || newSigs.has(sig)) continue
        newSigs.add(sig)
        rows.push(row)
      }
      const allowedRows = rows.slice(0, Math.max(0, limit - brandRows))
      appendRows(COMMENTS_CSV, COMMENTS_COLUMNS, allowedRows)
      appendedRows.push(...allowedRows)
      brandRows += allowedRows.length
      console.log(`product ${target.account}: reviews=${result.reviews.length}, appended=${allowedRows.length}, total_brand=${brandRows}`)
      await sleep(SLOW_MS)
    }
    if (captchaBlocked) break
  }

  const stamp = new Date().toISOString().replace(/[:.]/g, '-')
  const evidence = {
    collected_at: new Date().toISOString(),
    source: 'normal browser-rendered Shopee UI via manually verified Chrome CDP session',
    guardrails: 'No password, cookies, storage state, private user pages, orders, cart, chat, account profile, hidden endpoints or CAPTCHA bypass used.',
    dry_run: DRY_RUN,
    captcha_blocked: captchaBlocked,
    profileSummaries,
    productSummaries,
    appended_marketplace_review_rows: appendedRows.length,
    appended_by_brand: appendedRows.reduce((acc, row) => { acc[row.brand] = (acc[row.brand] || 0) + 1; return acc }, {}),
  }
  const evidencePath = path.join(EVIDENCE_DIR, `shopee_visible_dom_${stamp}.json`)
  fs.writeFileSync(evidencePath, JSON.stringify(evidence, null, 2), 'utf8')

  console.log(JSON.stringify({
    dryRun: DRY_RUN,
    captchaBlocked,
    profileSummaries,
    productsChecked: productSummaries.length,
    appendedMarketplaceReviewRows: appendedRows.length,
    appendedByBrand: evidence.appended_by_brand,
    evidencePath,
  }, null, 2))

  client.close()
}

main().catch(error => {
  console.error(error)
  process.exit(1)
})

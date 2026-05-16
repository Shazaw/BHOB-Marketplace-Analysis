import fs from 'node:fs'
import path from 'node:path'

const ROOT = process.cwd()
const CDP_HTTP = process.env.CDP_HTTP || 'http://172.25.176.1:9223'
const SOCIAL_CSV = path.join(ROOT, '01_outputs/final_datasets/BHOB_raw_social_posts_template.csv')
const COMMENTS_CSV = path.join(ROOT, '01_outputs/final_datasets/BHOB_raw_comments_reviews_template.csv')
const EVIDENCE_DIR = path.join(ROOT, '05_intermediate_evidence/tiktok_visible')

const PROFILE_TARGETS = [
  { brand: 'BHOB', account: 'bumiherbsoditibali', maxPosts: 40, detailPosts: 18, commentTarget: 40 },
  { brand: 'Sensatia Botanicals', account: 'sensatiabotanicals', maxPosts: 60, detailPosts: 24, commentTarget: 50 },
  { brand: 'Utama Spice', account: 'utamaspice', maxPosts: 60, detailPosts: 24, commentTarget: 50 },
  { brand: 'The Body Shop Indonesia', account: 'thebodyshopindo', maxPosts: 60, detailPosts: 28, commentTarget: 60 },
]

const SLOW_MS = Number(process.env.TIKTOK_SLOW_MS || 1600)
const PROFILE_ONLY = process.env.PROFILE_ONLY === '1'
const DETAILS_ONLY = process.env.DETAILS_ONLY === '1'
const DETAILS_MAX_PAGES = Number(process.env.DETAILS_MAX_PAGES || 0)
const DETAILS_SKIP_PAGES = Number(process.env.DETAILS_SKIP_PAGES || 0)
const COMMENT_TARGET = Number(process.env.COMMENT_TARGET || 180)
const NAVIGATION_METHOD = process.env.NAVIGATION_METHOD || 'page_navigate'
const DRY_RUN = process.env.DRY_RUN === '1'
const DETAIL_NAVIGATION_METHOD = process.env.DETAIL_NAVIGATION_METHOD || 'direct'
const CHECK_ALL_DETAILS = process.env.CHECK_ALL_DETAILS === '1'
const DETAIL_SCROLLS = Number(process.env.DETAIL_SCROLLS || 4)

const SOCIAL_POST_COLUMNS = [
  'record_type', 'brand', 'platform', 'account', 'post_url', 'post_date', 'date_quality',
  'post_type', 'caption', 'hashtags', 'likes', 'comments', 'views', 'saves', 'shares',
  'content_pillars', 'content_category', 'visual_style', 'key_message', 'strategic_purpose',
  'cta_type', 'trust_signal_used', 'audience_reaction_notes', 'observed_fact_notes',
  'interpretation_notes', 'why_engagement_likely_happened',
]

const COMMENTS_COLUMNS = [
  'record_type', 'brand', 'platform', 'account', 'source_url', 'product_url', 'review_url',
  'source_post_url', 'product_or_post', 'date', 'date_quality', 'rating', 'text',
  'text_completeness', 'themes', 'primary_theme', 'secondary_theme', 'sentiment',
  'purchase_stage', 'trust_signal', 'purchase_signal', 'emotional_signal', 'complaint_type',
  'observed_fact_notes', 'interpretation_notes',
]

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
  if (!rows.length) return
  const lines = rows.map(row => csvLine(columns, row)).join('\n')
  fs.appendFileSync(csvPath, `${lines}\n`, 'utf8')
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
      } else if (char === '"') {
        quoted = false
      } else {
        cell += char
      }
    } else if (char === '"') {
      quoted = true
    } else if (char === ',') {
      cells.push(cell)
      cell = ''
    } else {
      cell += char
    }
  }
  cells.push(cell)
  return cells
}

function normalizeText(value) {
  return String(value || '')
    .replace(/\u00a0/g, ' ')
    .replace(/[ \t]+/g, ' ')
    .replace(/\n{3,}/g, '\n\n')
    .trim()
}

function normalizeTikTokUrl(url) {
  const text = String(url || '').split('?')[0].replace(/\/?$/, '')
  const match = text.match(/^https:\/\/www\.tiktok\.com\/@[^/]+\/video\/\d+/)
  return match ? match[0] : text
}

function existingPostUrls(csvPath) {
  const text = fs.existsSync(csvPath) ? fs.readFileSync(csvPath, 'utf8') : ''
  const urls = new Set()
  for (const match of text.matchAll(/https:\/\/www\.tiktok\.com\/@[^,\s"]+\/video\/\d+/g)) {
    urls.add(normalizeTikTokUrl(match[0]))
  }
  return urls
}

function existingCommentSignatures(csvPath) {
  const text = fs.existsSync(csvPath) ? fs.readFileSync(csvPath, 'utf8') : ''
  const header = parseCsvLine(text.split(/\r?\n/, 1)[0] || '')
  const platformIdx = header.indexOf('platform')
  const sourceIdx = header.indexOf('source_post_url')
  const textIdx = header.indexOf('text')
  const signatures = new Set()
  for (const line of text.split(/\r?\n/)) {
    if (!line.startsWith('social_comment,')) continue
    const row = parseCsvLine(line)
    if (platformIdx >= 0 && row[platformIdx] !== 'TikTok') continue
    const url = sourceIdx >= 0 ? normalizeTikTokUrl(row[sourceIdx]) : ''
    const commentText = textIdx >= 0 ? row[textIdx] : ''
    signatures.add(`${url}|${commentText}`)
  }
  return signatures
}

function extractHashtags(text) {
  return [...new Set((String(text || '').match(/#[\p{L}\p{N}_]+/gu) || []))].join(' ')
}

function firstUsefulSentence(text) {
  const cleaned = normalizeText(text).replace(/#[\p{L}\p{N}_]+/gu, '').trim()
  const sentence = cleaned.split(/(?<=[.!?])\s+/u).find(part => part.length > 20) || cleaned
  return sentence.slice(0, 220)
}

function asMetric(value) {
  const text = normalizeText(value)
  if (!text) return 'not visible'
  const metric = text.match(/\b\d+(?:[.,]\d+)?\s*[KkMmBb]?\b/)
  return metric ? metric[0].replace(/\s+/g, '') : 'not visible'
}

function isMetricOnly(value) {
  return /^\d+(?:[.,]\d+)?\s*[KkMmBb]?$/.test(normalizeText(value))
}

function visibleCaption(...values) {
  for (const value of values) {
    const text = normalizeText(value)
    if (!text || text === 'not visible' || isMetricOnly(text)) continue
    if (/^\d+(?:[.,]\d+)?\s*[KkMmBb]?\s+Video detail page/i.test(text)) continue
    return text
  }
  return 'not visible'
}

function dateQuality(dateText) {
  const text = normalizeText(dateText)
  if (!text || text === 'not visible') return 'not_visible'
  if (/\b\d{4}[-/]\d{1,2}[-/]\d{1,2}\b/.test(text)) return 'exact_visible'
  if (/\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b/.test(text)) return 'exact_visible'
  if (/\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2},?\s+\d{4}\b/i.test(text)) return 'exact_visible'
  if (/\b\d+\s*(?:s|m|h|d|w|mo|y)\b/i.test(text) || /ago\b/i.test(text)) return 'relative_visible'
  if (/\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\b/i.test(text)) return 'month_visible'
  return 'not_visible'
}

function classifyContent(text, target) {
  const t = String(text || '').toLowerCase()
  const has = (...words) => words.some(word => t.includes(word))

  let pillar = 'brand_awareness'
  let category = 'general_wellness'
  let purpose = 'awareness'
  let trust = 'none visible'
  let format = 'short-form product or lifestyle video'
  let hook = 'caption-led or visual-first opening'
  let noise = 'moderate'
  let transferable = 'partly transferable to BHOB with calmer pacing and stronger Bali-rooted proof cues'

  if (has('ingredient', 'ingredients', 'natural', 'vegan', 'halal', 'bpom', 'certified', 'safe', 'paraben', 'sulfate', 'cruelty')) {
    pillar = 'ingredient_or_safety_trust'
    category = 'ingredient_benefit'
    purpose = 'education'
    trust = 'ingredient, certification, or safety cue'
    hook = 'ingredient or safety claim hook'
    transferable = 'highly transferable if evidence is specific and not overclaimed'
  } else if (has('how to', 'cara', 'tips', 'routine', 'step', 'pakai', 'use', 'tutorial', 'before', 'after')) {
    pillar = 'usage_education'
    category = 'skin_body_care'
    purpose = 'education'
    trust = 'use demonstration'
    format = 'tutorial or routine demonstration'
    hook = 'how-to or routine hook'
    transferable = 'highly transferable to BHOB through quiet ritual demos'
  } else if (has('sale', 'discount', 'promo', 'bundle', '%', 'shop', 'buy', 'checkout', 'diskon', 'gratis')) {
    pillar = 'commerce'
    category = 'promotion_or_conversion'
    purpose = 'conversion'
    trust = 'commercial offer'
    format = 'promotion-led short video'
    hook = 'deal or urgency hook'
    noise = 'high'
    transferable = 'use sparingly; can feel too commercial for BHOB if overused'
  } else if (has('refill', 'recycle', 'sustainable', 'sustainability', 'plastic', 'earth', 'planet', 'community', 'fair trade')) {
    pillar = 'sustainability'
    category = 'sustainability_story'
    purpose = 'trust-building'
    trust = 'sustainability cue'
    format = 'values or impact story'
    hook = 'values-led proof hook'
    transferable = 'transferable if connected to concrete Bali sourcing or low-waste practices'
  } else if (has('launch', 'new', 'baru', 'event', 'store', 'grand opening', 'booth', 'workshop')) {
    pillar = 'brand_activity'
    category = 'event_or_partnership'
    purpose = 'awareness'
    trust = 'activity or presence cue'
    format = 'event or launch recap'
    hook = 'newness or scene-setting hook'
  }

  if (has('pov', 'storytime', 'when you', 'jangan', 'stop', 'mistake', 'myth', 'secret')) {
    hook = 'TikTok-native narrative or problem hook'
    format = 'trend or POV-led video'
    noise = noise === 'high' ? 'high' : 'moderate_to_high'
  }

  if (target.account === 'thebodyshopindo' && noise === 'moderate') noise = 'moderate_to_high'

  return { pillar, category, purpose, trust, format, hook, noise, transferable }
}

function classifyComment(text) {
  const t = String(text || '').toLowerCase()
  const has = (...words) => words.some(word => t.includes(word))
  let primary = 'general_reaction'
  let secondary = ''
  let sentiment = 'neutral'
  let purchaseStage = 'awareness'
  let trust = ''
  let purchaseSignal = ''
  let emotional = ''
  let complaint = ''

  if (has('love', 'suka', 'bagus', 'cantik', '😍', '❤️', '❤', 'need', 'want', 'mau', 'please')) sentiment = 'positive'
  if (has('price', 'harga', 'berapa', 'mahal', 'murah')) secondary = 'price_value'
  if (has('where', 'buy', 'beli', 'order', 'checkout', 'link', 'shop', 'shopee', 'tokopedia', 'offline', 'store', 'dm', 'mana')) {
    primary = 'purchase_or_info_request'
    purchaseStage = 'consideration'
    purchaseSignal = 'request for purchase channel, price, or product information'
  }
  if (has('safe', 'aman', 'bpom', 'halal', 'ingredient', 'ingredients', 'cocok', 'sensitive', 'pregnant', 'hamil', 'jerawat', 'acne', 'allergy')) {
    if (primary === 'general_reaction') primary = 'trust_safety_or_suitability_question'
    trust = 'safety, suitability, ingredient, BPOM, or halal language'
    purchaseStage = purchaseStage === 'awareness' ? 'consideration' : purchaseStage
  }
  if (has('love', 'suka', 'need', 'want', 'mau', '😍', '❤️', '❤')) emotional = 'positive emotional response'
  if (has('not', 'nggak', 'gak', 'ga ', 'bad', 'jelek', 'complaint', 'problem', 'kecewa', 'mahal')) {
    sentiment = sentiment === 'positive' ? 'mixed' : 'mixed'
    complaint = secondary === 'price_value' ? 'price concern' : 'general concern'
  }

  return {
    themes: [primary, secondary].filter(Boolean).join('; '),
    primary,
    secondary,
    sentiment,
    purchaseStage,
    trust,
    purchaseSignal,
    emotional,
    complaint,
  }
}

function postRowFromEvidence(item, detailData) {
  const caption = visibleCaption(detailData?.caption, item.caption, item.altText, item.cardText)
  const profileText = [item.altText, isMetricOnly(item.cardText) ? '' : item.cardText].filter(Boolean).join(' ')
  const textForCoding = [caption === 'not visible' ? '' : caption, profileText].filter(Boolean).join(' ')
  const classification = classifyContent(textForCoding, item)
  const visibleDate = normalizeText(detailData?.date || item.date || 'not visible') || 'not visible'
  const observedNotes = [
    `Collected from normal browser-rendered TikTok UI on 2026-05-16.`,
    `Profile/video visible URL: ${item.href}.`,
    item.cardText && !isMetricOnly(item.cardText) ? `Visible profile-card text: ${normalizeText(item.cardText).slice(0, 500)}` : '',
    detailData ? 'Video page opened in browser for visible caption/date/metric/comment extraction.' : 'Video detail page was not opened; profile-grid visible data only.',
  ].filter(Boolean).join(' ')

  return {
    record_type: 'social_post',
    brand: item.brand,
    platform: 'TikTok',
    account: item.account,
    post_url: item.href,
    post_date: visibleDate,
    date_quality: dateQuality(visibleDate),
    post_type: 'short_video',
    caption,
    hashtags: extractHashtags(textForCoding),
    likes: detailData?.likes || 'not visible',
    comments: detailData?.comments || 'not visible',
    views: detailData?.views || item.views || 'not visible',
    saves: detailData?.saves || 'not visible',
    shares: detailData?.shares || 'not visible',
    content_pillars: classification.pillar,
    content_category: classification.category,
    visual_style: `${classification.format}; hook=${classification.hook}; noise=${classification.noise}`,
    key_message: firstUsefulSentence(caption === 'not visible' ? textForCoding : caption) || 'not visible',
    strategic_purpose: classification.purpose,
    cta_type: /shop|buy|order|checkout|link|dm|beli|promo|sale|diskon/i.test(textForCoding) ? 'shop_or_conversion_cta' : 'none visible',
    trust_signal_used: classification.trust,
    audience_reaction_notes: detailData?.commentRows?.length ? `${detailData.commentRows.length} visible TikTok comments captured from video page.` : 'No visible comments captured for this row.',
    observed_fact_notes: observedNotes,
    interpretation_notes: `Coder categorized from visible TikTok profile/video UI only; hidden metrics, non-visible fields, usernames, and private data were not collected. Transferability note: ${classification.transferable}.`,
    why_engagement_likely_happened: classification.purpose === 'education'
      ? 'Useful demonstration, ingredient, or safety topic may invite saves and product-suitability questions.'
      : classification.purpose === 'conversion'
        ? 'Commercial offer or urgency may drive comments about price, stock, and purchase channel.'
        : 'TikTok-native visual pacing, newness, or brand-recognition cues may drive discovery engagement.',
  }
}

function commentRowsFromDetail(item, postRow, detailData) {
  return (detailData.commentRows || []).map(comment => {
    const c = classifyComment(comment.text)
    return {
      record_type: 'social_comment',
      brand: item.brand,
      platform: 'TikTok',
      account: item.account,
      source_url: item.href,
      product_url: '',
      review_url: '',
      source_post_url: item.href,
      product_or_post: postRow.key_message || item.href,
      date: comment.date || 'not visible',
      date_quality: dateQuality(comment.date),
      rating: '',
      text: comment.text,
      text_completeness: 'full_visible',
      themes: c.themes,
      primary_theme: c.primary,
      secondary_theme: c.secondary,
      sentiment: c.sentiment,
      purchase_stage: c.purchaseStage,
      trust_signal: c.trust,
      purchase_signal: c.purchaseSignal,
      emotional_signal: c.emotional,
      complaint_type: c.complaint,
      observed_fact_notes: 'Visible public TikTok comment text; commenter identity intentionally not recorded.',
      interpretation_notes: 'Comment theme and sentiment coded from visible text only.',
    }
  })
}

class CDPClient {
  constructor(wsUrl) {
    this.wsUrl = wsUrl
    this.nextId = 1
    this.pending = new Map()
  }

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
      }, Number(process.env.CDP_METHOD_TIMEOUT_MS || 18000))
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
  const result = await client.send('Runtime.evaluate', {
    expression,
    awaitPromise: true,
    returnByValue: true,
  })
  if (result.exceptionDetails) {
    const details = result.exceptionDetails
    const description = details.exception?.description || details.exception?.value || details.text || 'Runtime evaluation failed'
    throw new Error(description)
  }
  return result.result.value
}

async function navigate(client, url) {
  if (NAVIGATION_METHOD === 'location') {
    await client.send('Runtime.evaluate', {
      expression: `(() => { setTimeout(() => { window.location.href = ${JSON.stringify(url)} }, 0); return true })()`,
      awaitPromise: false,
      returnByValue: true,
    })
    await sleep(7500)
    return
  }
  await client.send('Page.navigate', { url })
  await sleep(7500)
}

async function collectProfileLinks(client, target) {
  await navigate(client, `https://www.tiktok.com/@${target.account}`)
  const seen = new Map()
  let stagnant = 0
  let lastCount = 0
  let blockedText = ''
  let refreshAttempts = 0

  for (let i = 0; i < 42 && seen.size < target.maxPosts && stagnant < 8; i += 1) {
    const snapshot = await evaluate(client, String.raw`(() => {
      const brand = ${JSON.stringify(target.brand)};
      const account = ${JSON.stringify(target.account)};
      const bodyText = document.body?.innerText || '';
      const hardBlocked = /captcha|verify you are human|log in to tiktok to view|couldn't find this account|access denied/i.test(bodyText);
      const recoverableError = /something went wrong|sorry about that|please try again later/i.test(bodyText);
      const anchors = [...document.querySelectorAll('a[href]')]
        .filter(a => (a.getAttribute('href') || '').includes('/@' + account + '/video/'));
      const rows = anchors.map(a => {
        const href = new URL(a.getAttribute('href'), location.origin).href.split('?')[0].replace(/\/?$/, '');
        const card = a.closest('[data-e2e="user-post-item"], div, article') || a;
        const text = (card.innerText || a.innerText || '').trim();
        const aria = [a.getAttribute('aria-label'), a.getAttribute('title')].filter(Boolean).join(' ');
        const altText = [...card.querySelectorAll('img')].map(img => img.alt || '').filter(Boolean).join(' | ');
        const metricCandidates = [
          ...card.querySelectorAll('[data-e2e*="view"], strong, span')
        ].map(el => (el.innerText || el.getAttribute('aria-label') || '').trim()).filter(Boolean);
        const views = metricCandidates.find(text => /^\d+(?:[.,]\d+)?\s*[KkMmBb]?$/.test(text)) || '';
        return { brand, account, href, cardText: [aria, text].filter(Boolean).join(' | '), altText, views };
      });
      let refreshClicked = false;
      if (!rows.length && recoverableError) {
        const refreshButton = [...document.querySelectorAll('button, [role="button"]')]
          .find(el => /refresh/i.test(el.innerText || el.textContent || el.getAttribute('aria-label') || ''));
        if (refreshButton) {
          refreshButton.click();
          refreshClicked = true;
        }
      }
      return { hardBlocked, recoverableError, refreshClicked, blockedText: bodyText.slice(0, 900), rows };
    })()`)

    if (snapshot.hardBlocked && !snapshot.rows.length) {
      blockedText = normalizeText(snapshot.blockedText)
      break
    }
    if (!snapshot.rows?.length && snapshot.recoverableError && refreshAttempts < 3) {
      refreshAttempts += 1
      await sleep(snapshot.refreshClicked ? 6500 : 3000)
      if (!snapshot.refreshClicked) await client.send('Page.reload', { ignoreCache: false })
      await sleep(5500)
      continue
    }
    if (!snapshot.rows?.length && snapshot.recoverableError) {
      blockedText = normalizeText(snapshot.blockedText)
      break
    }
    for (const item of snapshot.rows || []) {
      const href = normalizeTikTokUrl(item.href)
      if (!href.includes(`/@${target.account}/video/`)) continue
      if (!seen.has(href)) seen.set(href, { ...item, href, views: asMetric(item.views) })
    }
    stagnant = seen.size === lastCount ? stagnant + 1 : 0
    lastCount = seen.size
    await evaluate(client, `(() => { window.scrollBy(0, Math.floor(window.innerHeight * 1.35)); return true })()`)
    await sleep(SLOW_MS)
  }

  return { links: [...seen.values()].slice(0, target.maxPosts), blockedText }
}

async function collectSearchLinks(client, target, existingLinks) {
  await navigate(client, `https://www.tiktok.com/search/video?q=${encodeURIComponent(`@${target.account}`)}`)
  const seen = new Map(existingLinks.map(item => [normalizeTikTokUrl(item.href), item]))
  let stagnant = 0
  let lastCount = seen.size
  let blockedText = ''

  for (let i = 0; i < 24 && seen.size < target.maxPosts && stagnant < 7; i += 1) {
    const snapshot = await evaluate(client, String.raw`(() => {
      const brand = ${JSON.stringify(target.brand)};
      const account = ${JSON.stringify(target.account)};
      const bodyText = document.body?.innerText || '';
      const hardBlocked = /captcha|verify you are human|log in to tiktok to view|access denied/i.test(bodyText);
      const anchors = [...document.querySelectorAll('a[href]')]
        .filter(a => (a.getAttribute('href') || '').includes('/@' + account + '/video/'));
      const rows = anchors.map(a => {
        const href = new URL(a.getAttribute('href'), location.origin).href.split('?')[0].replace(/\/?$/, '');
        const card = a.closest('[data-e2e*="search"], div, article') || a;
        const text = (card.innerText || a.innerText || '').trim();
        const aria = [a.getAttribute('aria-label'), a.getAttribute('title')].filter(Boolean).join(' ');
        const altText = [...card.querySelectorAll('img')].map(img => img.alt || '').filter(Boolean).join(' | ');
        const metricCandidates = [...card.querySelectorAll('[data-e2e*="view"], strong, span')]
          .map(el => (el.innerText || el.getAttribute('aria-label') || '').trim()).filter(Boolean);
        const views = metricCandidates.find(text => /^\d+(?:[.,]\d+)?\s*[KkMmBb]?$/.test(text)) || '';
        return { brand, account, href, cardText: [aria, text].filter(Boolean).join(' | '), altText, views };
      });
      return { hardBlocked, blockedText: bodyText.slice(0, 900), rows };
    })()`)

    if (snapshot.hardBlocked && !snapshot.rows?.length) {
      blockedText = normalizeText(snapshot.blockedText)
      break
    }
    for (const item of snapshot.rows || []) {
      const href = normalizeTikTokUrl(item.href)
      if (!href.includes(`/@${target.account}/video/`)) continue
      if (!seen.has(href)) seen.set(href, { ...item, href, views: asMetric(item.views) })
    }
    stagnant = seen.size === lastCount ? stagnant + 1 : 0
    lastCount = seen.size
    await evaluate(client, `(() => { window.scrollBy(0, Math.floor(window.innerHeight * 1.25)); return true })()`)
    await sleep(SLOW_MS)
  }

  return { links: [...seen.values()].slice(0, target.maxPosts), blockedText }
}

async function scrollLikelyCommentContainers(client) {
  await evaluate(client, `(() => {
    const containers = [...document.querySelectorAll('div, section, aside, main')]
      .filter(el => el.scrollHeight > el.clientHeight + 120)
      .sort((a, b) => (b.scrollHeight - b.clientHeight) - (a.scrollHeight - a.clientHeight));
    for (const el of containers.slice(0, 6)) el.scrollTop += Math.floor(el.clientHeight * 0.9);
    window.scrollBy(0, Math.floor(window.innerHeight * 0.8));
    return true;
  })()`)
}

async function clickVisiblePoint(client, point) {
  await client.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: point.x, y: point.y })
  await client.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: point.x, y: point.y, button: 'left', clickCount: 1 })
  await client.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: point.x, y: point.y, button: 'left', clickCount: 1 })
}

async function openCommentsPanel(client) {
  for (let attempt = 0; attempt < 3; attempt += 1) {
    const point = await evaluate(client, String.raw`(() => {
      const viewportHeight = window.innerHeight || document.documentElement.clientHeight || 900;
      const viewportWidth = window.innerWidth || document.documentElement.clientWidth || 900;
      const visibleBox = el => {
        const r = el.getBoundingClientRect();
        if (r.width < 5 || r.height < 5 || r.bottom < 0 || r.top > viewportHeight || r.right < 0 || r.left > viewportWidth) return null;
        return { x: Math.floor(r.left + r.width / 2), y: Math.floor(r.top + r.height / 2), top: r.top };
      };
      const commentButtons = [...document.querySelectorAll('button, [role="button"]')]
        .map(el => ({ el, box: visibleBox(el), label: [el.getAttribute('aria-label'), el.innerText, el.textContent].filter(Boolean).join(' ') }))
        .filter(row => row.box && /read or add comments|\bcomments?\b/i.test(row.label))
        .filter(row => !/log in/i.test(row.label));
      const countButton = commentButtons.find(row => /read or add comments/i.test(row.label));
      const tabButton = commentButtons.find(row => /^\s*comments\s*$/i.test(row.label));
      const target = countButton || tabButton;
      return target ? { x: target.box.x, y: target.box.y } : null;
    })()`)
    if (!point) return false
    await clickVisiblePoint(client, point)
    await sleep(2200)
    const opened = await evaluate(client, String.raw`(() => document.querySelectorAll('[data-e2e="comment-level-1"]').length > 0 || /\b\d+\s+comments\b/i.test(document.body?.innerText || ''))()`)
    if (opened) return true
  }
  return false
}

async function scrollCommentPanel(client) {
  await evaluate(client, String.raw`(() => {
    const viewportWidth = window.innerWidth || document.documentElement.clientWidth || 900;
    const candidates = [...document.querySelectorAll('div, section, aside, main')]
      .map(el => ({ el, rect: el.getBoundingClientRect(), text: el.innerText || '' }))
      .filter(row => row.rect.left > viewportWidth * 0.45 && row.el.scrollHeight > row.el.clientHeight + 80)
      .filter(row => /comments?|reply/i.test(row.text))
      .sort((a, b) => (b.el.scrollHeight - b.el.clientHeight) - (a.el.scrollHeight - a.el.clientHeight));
    const panel = candidates[0];
    if (panel) panel.el.scrollTop += Math.floor(panel.el.clientHeight * 0.75);
    return Boolean(panel);
  })()`)
}

async function recoverTikTokDetailPage(client) {
  let state = await evaluate(client, String.raw`(() => {
    const bodyText = document.body?.innerText || '';
    const blocked = location.href.startsWith('chrome-error://') || /access to www\.tiktok\.com was denied|http error 403/i.test(bodyText);
    const waiting = /^\s*please wait\.\.\.\s*$/i.test(bodyText) || /please wait\.\.\./i.test(bodyText);
    const recoverableError = /something went wrong|sorry about that|please try again later/i.test(bodyText);
    return { href: location.href, bodyPreview: bodyText.slice(0, 500), blocked, waiting, recoverableError };
  })()`)

  for (let attempt = 0; attempt < 4 && (state.blocked || state.waiting || state.recoverableError); attempt += 1) {
    const clickedRefresh = await evaluate(client, String.raw`(() => {
      const refreshButton = [...document.querySelectorAll('button, [role="button"]')]
        .find(el => /refresh|reload/i.test(el.innerText || el.textContent || el.getAttribute('aria-label') || ''));
      if (!refreshButton) return false;
      refreshButton.click();
      return true;
    })()`)
    if (!clickedRefresh) await client.send('Page.reload', { ignoreCache: false })
    await sleep(6500)
    state = await evaluate(client, String.raw`(() => {
      const bodyText = document.body?.innerText || '';
      const blocked = location.href.startsWith('chrome-error://') || /access to www\.tiktok\.com was denied|http error 403/i.test(bodyText);
      const waiting = /^\s*please wait\.\.\.\s*$/i.test(bodyText) || /please wait\.\.\./i.test(bodyText);
      const recoverableError = /something went wrong|sorry about that|please try again later/i.test(bodyText);
      return { href: location.href, bodyPreview: bodyText.slice(0, 500), blocked, waiting, recoverableError };
    })()`)
  }

  return state
}

async function collectPostDetail(client, item, perPostCommentLimit) {
  if (DETAIL_NAVIGATION_METHOD === 'profile_click') {
    const clicked = await openVideoFromProfile(client, item)
    if (!clicked) await navigate(client, item.href)
  } else {
    await navigate(client, item.href)
  }
  const accessState = await recoverTikTokDetailPage(client)
  await openCommentsPanel(client)
  for (let i = 0; i < DETAIL_SCROLLS; i += 1) {
    await scrollCommentPanel(client)
    await sleep(900)
  }

  return evaluate(client, String.raw`(() => {
    const clean = value => String(value || '').replace(/\u00a0/g, ' ').replace(/[ \t]+/g, ' ').trim();
    const textOf = selector => {
      const el = document.querySelector(selector);
      return el ? clean(el.innerText || el.textContent || el.getAttribute('aria-label') || '') : '';
    };
    const metricFor = labels => {
      const selectors = [
        '[data-e2e="like-count"]', '[data-e2e="comment-count"]', '[data-e2e="undefined-count"]',
        '[data-e2e="share-count"]', '[data-e2e="browse-like-count"]', '[data-e2e="browse-comment-count"]',
        '[data-e2e="browse-save-count"]', '[data-e2e="browse-share-count"]'
      ];
      const keyed = selectors.map(sel => document.querySelector(sel)).filter(Boolean);
      for (const el of keyed) {
        const label = clean([el.getAttribute('aria-label'), el.getAttribute('data-e2e'), el.closest('button')?.getAttribute('aria-label')].filter(Boolean).join(' ')).toLowerCase();
        if (labels.some(word => label.includes(word))) return clean(el.innerText || el.textContent || el.getAttribute('aria-label'));
      }
      const elements = [...document.querySelectorAll('button, strong, span, div')];
      for (const el of elements) {
        const label = clean([el.getAttribute('aria-label'), el.innerText, el.textContent].filter(Boolean).join(' ')).toLowerCase();
        if (!labels.some(word => label.includes(word))) continue;
        const metric = label.match(/\b\d+(?:[.,]\d+)?\s*[kmb]?\b/i);
        if (metric) return metric[0];
      }
      return '';
    };

    const captionCandidates = [
      '[data-e2e="browse-video-desc"]', '[data-e2e="video-desc"]', 'h1[data-e2e="browse-video-desc"]',
      '[data-e2e="search-card-video-caption"]', '[data-e2e="video-caption"]'
    ].map(textOf).filter(Boolean);
    let caption = captionCandidates[0] || '';
    if (!caption) {
      const h1 = [...document.querySelectorAll('h1, h2, [role="heading"]')].map(el => clean(el.innerText || el.textContent)).find(text => text.length > 8);
      caption = h1 || '';
    }

    const bodyText = document.body?.innerText || '';
    const dateCandidates = [
      ...[...document.querySelectorAll('[data-e2e*="date"], time')].map(el => clean(el.innerText || el.textContent || el.getAttribute('datetime'))),
      ...(bodyText.match(/\b(?:\d{4}[-/]\d{1,2}[-/]\d{1,2}|\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2},?\s+\d{4}|\d+\s*(?:s|m|h|d|w|mo|y) ago)\b/gi) || [])
    ].filter(Boolean);

    const commentRows = [];
    const controlText = /^(Reply|Like|View replies|View more replies|Creator|Pinned|Follow|Following|Log in|Sign up|See translation|Translate)$/i;
    const dateText = /^(?:\d+\s*(?:s|m|h|d|w|mo|y)(?:\s+ago)?|\d{1,2}-\d{1,2}|\d{4}[-/]\d{1,2}[-/]\d{1,2}|\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|·?\s*\d{4}[-/]\d{1,2}[-/]\d{1,2})$/i;
    const textNodes = [...document.querySelectorAll('[data-e2e="comment-level-1"]')];
    for (const textNode of textNodes) {
      const text = clean(textNode.innerText || textNode.textContent || '');
      if (text.length < 2 || text.length > 600) continue;
      if (controlText.test(text) || dateText.test(text)) continue;
      if (/^@?[A-Za-z0-9._]{2,30}$/.test(text)) continue;
      if (/^\d+(?:[.,]\d+)?\s*[KkMmBb]?$/.test(text)) continue;
      if (caption && text === caption) continue;
      if (!text || commentRows.some(row => row.text === text)) continue;
      const item = textNode.closest('[class*="CommentObjectWrapper"], [class*="CommentItemWrapper"], div') || textNode;
      const itemLines = clean(item.innerText || item.textContent || '').split(/\n+/).map(clean).filter(Boolean);
      const date = itemLines.find(line => dateText.test(line.replace(/^·\s*/, ''))) || 'not visible';
      commentRows.push({ text, date });
      if (commentRows.length >= ${Number(perPostCommentLimit)}) break;
    }

    return {
      url: location.href.split('?')[0],
      accessState: ${JSON.stringify(accessState)},
      title: document.title,
      bodyPreview: clean(bodyText).slice(0, 1200),
      caption,
      date: dateCandidates[0] || '',
      likes: metricFor(['like']),
      comments: metricFor(['comment']),
      saves: metricFor(['save', 'favorite']),
      shares: metricFor(['share']),
      views: metricFor(['view']),
      commentRows,
    };
  })()`)
}

async function openVideoFromProfile(client, item) {
  await navigate(client, `https://www.tiktok.com/@${item.account}`)
  const targetHref = normalizeTikTokUrl(item.href)
  for (let i = 0; i < 48; i += 1) {
    const result = await evaluate(client, String.raw`(() => {
      const targetHref = ${JSON.stringify(targetHref)};
      const normalize = href => new URL(href, location.origin).href.split('?')[0].replace(/\/?$/, '');
      const anchor = [...document.querySelectorAll('a[href]')]
        .find(a => normalize(a.getAttribute('href')) === targetHref);
      if (anchor) {
        anchor.scrollIntoView({ block: 'center', inline: 'center' });
        const rect = anchor.getBoundingClientRect();
        return {
          found: true,
          href: normalize(anchor.getAttribute('href')),
          x: Math.max(1, Math.floor(rect.left + rect.width / 2)),
          y: Math.max(1, Math.floor(rect.top + rect.height / 2))
        };
      }
      window.scrollBy(0, Math.floor(window.innerHeight * 1.35));
      return { found: false, href: '', x: 0, y: 0 };
    })()`)
    if (result.found) {
      await client.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: result.x, y: result.y })
      await client.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: result.x, y: result.y, button: 'left', clickCount: 1 })
      await client.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: result.x, y: result.y, button: 'left', clickCount: 1 })
      await sleep(7500)
      return true
    }
    await sleep(900)
  }
  return false
}

async function main() {
  fs.mkdirSync(EVIDENCE_DIR, { recursive: true })
  const wsUrl = await getPageWebSocket()
  const client = new CDPClient(wsUrl)
  await client.connect()
  await client.send('Page.enable')
  await client.send('Runtime.enable')

  const allLinks = []
  const profileSummaries = []

  if (DETAILS_ONLY) {
    const evidencePath = process.env.LINKS_FILE
    if (!evidencePath) throw new Error('DETAILS_ONLY=1 requires LINKS_FILE=/path/to/tiktok_visible_dom.json')
    const evidence = JSON.parse(fs.readFileSync(evidencePath, 'utf8'))
    allLinks.push(...(evidence.links || []))
    profileSummaries.push(...(evidence.profileSummaries || []))
  } else {
    for (const target of PROFILE_TARGETS) {
      const { links, blockedText } = await collectProfileLinks(client, target)
      let finalLinks = links
      let searchBlockedText = ''
      if (!finalLinks.length && blockedText) {
        const searchResult = await collectSearchLinks(client, target, finalLinks)
        finalLinks = searchResult.links
        searchBlockedText = searchResult.blockedText
      }
      allLinks.push(...finalLinks)
      profileSummaries.push({
        account: target.account,
        requested: target.maxPosts,
        collected: finalLinks.length,
        profileBlockedText: blockedText,
        searchFallbackCollected: Math.max(0, finalLinks.length - links.length),
        searchBlockedText,
      })
      console.log(`profile ${target.account}: ${finalLinks.length}${blockedText ? ' profile_limited' : ''}${searchBlockedText ? ' search_limited' : ''}`)
      await sleep(2500)
    }
  }

  const uniqueLinks = [...new Map(allLinks.map(item => [normalizeTikTokUrl(item.href), item])).values()]
  const details = new Map()
  const existingCommentLines = existingCommentSignatures(COMMENTS_CSV)
  const newCommentSigs = new Set()
  const incrementalCommentRows = []

  if (!PROFILE_ONLY) {
    const detailQueue = []
    for (const target of PROFILE_TARGETS) {
      const accountLinks = uniqueLinks.filter(item => item.account === target.account)
      detailQueue.push(...(CHECK_ALL_DETAILS ? accountLinks : accountLinks.slice(0, target.detailPosts)))
    }
    if (DETAILS_SKIP_PAGES > 0) detailQueue.splice(0, DETAILS_SKIP_PAGES)
    if (DETAILS_MAX_PAGES > 0) detailQueue.splice(DETAILS_MAX_PAGES)

    const commentsByAccount = new Map()
    for (const item of detailQueue) {
      const target = PROFILE_TARGETS.find(row => row.account === item.account) || { commentTarget: 40 }
      const accountCommentCount = commentsByAccount.get(item.account) || 0
      if (!CHECK_ALL_DETAILS && accountCommentCount >= target.commentTarget && incrementalCommentRows.length >= COMMENT_TARGET) continue

      try {
        const rawDetail = await collectPostDetail(client, item, 12)
        rawDetail.likes = asMetric(rawDetail.likes)
        rawDetail.comments = asMetric(rawDetail.comments)
        rawDetail.views = asMetric(rawDetail.views) === 'not visible' ? item.views : asMetric(rawDetail.views)
        rawDetail.saves = asMetric(rawDetail.saves)
        rawDetail.shares = asMetric(rawDetail.shares)
        rawDetail.caption = normalizeText(rawDetail.caption)
        rawDetail.commentRows = (rawDetail.commentRows || [])
          .map(row => ({ ...row, text: normalizeText(row.text) }))
          .filter(row => row.text && !/^@?[A-Za-z0-9._]{2,30}$/.test(row.text))
        details.set(item.href, rawDetail)

        const postRow = postRowFromEvidence(item, rawDetail)
        const newRows = []
        for (const commentRow of commentRowsFromDetail(item, postRow, rawDetail)) {
          const sig = `${commentRow.source_post_url}|${commentRow.text}`
          if (existingCommentLines.has(sig) || newCommentSigs.has(sig)) continue
          newCommentSigs.add(sig)
          newRows.push(commentRow)
        }
        if (!DRY_RUN) appendRows(COMMENTS_CSV, COMMENTS_COLUMNS, newRows)
        incrementalCommentRows.push(...newRows)
        commentsByAccount.set(item.account, accountCommentCount + newRows.length)
        const accessNote = rawDetail.accessState?.blocked ? ' blocked' : rawDetail.accessState?.waiting ? ' waiting' : rawDetail.accessState?.recoverableError ? ' recoverable_error' : ''
        console.log(`detail ${item.account} ${item.href}: comments=${rawDetail.commentRows.length}, appended=${newRows.length}${accessNote}`)
        if (!CHECK_ALL_DETAILS && incrementalCommentRows.length >= COMMENT_TARGET) break
      } catch (error) {
        console.warn(`detail failed ${item.href}: ${error.message}`)
      }
      await sleep(1800)
    }
  }

  const existingUrls = existingPostUrls(SOCIAL_CSV)
  const postRows = []
  for (const item of uniqueLinks) {
    const detailData = details.get(item.href)
    const postRow = postRowFromEvidence(item, detailData)
    if (!existingUrls.has(item.href)) postRows.push(postRow)
  }
  if (!DRY_RUN) appendRows(SOCIAL_CSV, SOCIAL_POST_COLUMNS, postRows)

  const stamp = new Date().toISOString().replace(/[:.]/g, '-')
  const evidence = {
    collected_at: new Date().toISOString(),
    source: 'normal browser-rendered TikTok UI via manually opened Chrome CDP session',
    guardrails: 'No password, cookies, storage state, private content, hidden endpoints or anti-bot bypass used.',
    profileSummaries,
    unique_profile_links: uniqueLinks.length,
    detail_pages_opened: details.size,
    appended_social_post_rows: postRows.length,
    appended_social_comment_rows: incrementalCommentRows.length,
    dry_run: DRY_RUN,
    links: uniqueLinks,
    details: Object.fromEntries(details.entries()),
  }
  const evidencePath = path.join(EVIDENCE_DIR, `tiktok_visible_dom_${stamp}.json`)
  fs.writeFileSync(evidencePath, JSON.stringify(evidence, null, 2), 'utf8')

  console.log(JSON.stringify({
    profileSummaries,
    uniqueProfileLinks: uniqueLinks.length,
    detailPagesOpened: details.size,
    appendedSocialPostRows: postRows.length,
    appendedSocialCommentRows: incrementalCommentRows.length,
    dryRun: DRY_RUN,
    evidencePath,
  }, null, 2))

  client.close()
}

main().catch(error => {
  console.error(error)
  process.exit(1)
})

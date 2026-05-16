import fs from 'node:fs'
import path from 'node:path'

const ROOT = process.cwd()
const CDP_HTTP = process.env.CDP_HTTP || 'http://127.0.0.1:9222'
const SOCIAL_CSV = path.join(ROOT, '01_outputs/final_datasets/BHOB_raw_social_posts_template.csv')
const COMMENTS_CSV = path.join(ROOT, '01_outputs/final_datasets/BHOB_raw_comments_reviews_template.csv')
const EVIDENCE_DIR = path.join(ROOT, '05_intermediate_evidence/instagram_visible')

const PROFILE_TARGETS = [
  { brand: 'BHOB', account: 'bumiherbsoditibali', maxPosts: 55, detailPosts: 8 },
  { brand: 'BHOB', account: 'bumiherbs.official', maxPosts: 35, detailPosts: 8 },
  { brand: 'BHOB', account: 'oditibali.official', maxPosts: 35, detailPosts: 8 },
  { brand: 'Sensatia Botanicals', account: 'sensatiabotanicals', maxPosts: 90, detailPosts: 45 },
  { brand: 'Utama Spice', account: 'utamaspice', maxPosts: 90, detailPosts: 45 },
  { brand: 'The Body Shop Indonesia', account: 'thebodyshopindo', maxPosts: 90, detailPosts: 45 },
]

const COMMENT_TARGET = Number(process.env.COMMENT_TARGET || 225)
const SLOW_MS = Number(process.env.INSTAGRAM_SLOW_MS || 1000)
const PROFILE_ONLY = process.env.PROFILE_ONLY === '1'
const DETAILS_ONLY = process.env.DETAILS_ONLY === '1'
const DETAILS_MAX_PAGES = Number(process.env.DETAILS_MAX_PAGES || 0)
const DETAILS_SKIP_PAGES = Number(process.env.DETAILS_SKIP_PAGES || 0)
const NAVIGATION_METHOD = process.env.NAVIGATION_METHOD || 'page_navigate'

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

function existingFieldValues(csvPath, columnName) {
  const text = fs.existsSync(csvPath) ? fs.readFileSync(csvPath, 'utf8') : ''
  const header = text.split(/\r?\n/, 1)[0].split(',')
  const idx = header.indexOf(columnName)
  const values = new Set()
  if (idx < 0) return values
  const regex = /https:\/\/www\.instagram\.com\/[A-Za-z0-9_.-]+\/(?:p|reel)\/[^,\s"]+\/?|https:\/\/www\.instagram\.com\/(?:p|reel)\/[^,\s"]+\/?/g
  for (const match of text.matchAll(regex)) values.add(normalizeInstagramUrl(match[0]))
  return values
}

function existingCommentSignatures(csvPath) {
  const text = fs.existsSync(csvPath) ? fs.readFileSync(csvPath, 'utf8') : ''
  const header = parseCsvLine(text.split(/\r?\n/, 1)[0] || '')
  const sourceIdx = header.indexOf('source_post_url')
  const textIdx = header.indexOf('text')
  const signatures = new Set()
  for (const line of text.split(/\r?\n/)) {
    if (!line.startsWith('social_comment,')) continue
    const row = parseCsvLine(line)
    const url = sourceIdx >= 0 ? normalizeInstagramUrl(row[sourceIdx]) : ''
    const commentText = textIdx >= 0 ? row[textIdx] : ''
    signatures.add(`${url}|${commentText}`)
  }
  return signatures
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

function normalizeInstagramUrl(url) {
  return String(url || '').split('?')[0].replace(/\/?$/, '/')
}

function normalizeText(value) {
  return String(value || '').replace(/\u00a0/g, ' ').replace(/[ \t]+/g, ' ').trim()
}

function extractHashtags(text) {
  return [...new Set((String(text || '').match(/#[\p{L}\p{N}_]+/gu) || []))].join(' ')
}

function firstUsefulSentence(text) {
  const cleaned = normalizeText(text).replace(/#[\p{L}\p{N}_]+/gu, '').trim()
  const sentence = cleaned.split(/(?<=[.!?])\s+/u).find(part => part.length > 20) || cleaned
  return sentence.slice(0, 220)
}

function parseGridDate(text) {
  const source = String(text || '')
  const match = source.match(/\b(?:on|shared by [^\n]+ on)\s+([A-Z][a-z]+\s+\d{1,2},\s+\d{4})\b/)
  if (match) return { date: match[1], quality: 'visible_accessibility_alt' }
  return { date: 'not visible', quality: 'not_visible' }
}

function classifyContent(text, postType) {
  const t = String(text || '').toLowerCase()
  const has = (...words) => words.some(word => t.includes(word))
  let pillar = 'brand_awareness'
  let category = 'general_wellness'
  let purpose = 'awareness'
  let trust = 'none visible'

  if (has('expo', 'osaka', 'partnership', 'global mission', 'world expo')) {
    pillar = 'institutional_credibility'
    category = 'event_or_partnership'
    purpose = 'trust-building'
    trust = 'institutional or partnership proof'
  } else if (has('ingredient', 'lemongrass', 'pandan', 'clove', 'ginger', 'cinnamon', 'bamboo charcoal', 'oat', 'coconut oil', 'natural ingredients')) {
    pillar = 'ingredient_education'
    category = 'ingredient_benefit'
    purpose = 'education'
    trust = 'ingredient transparency'
  } else if (has('sustainable', 'sustainability', 'refill', 'recycle', 'low waste', 'plastic')) {
    pillar = 'sustainability'
    category = 'sustainability_story'
    purpose = 'trust-building'
    trust = 'sustainability cue'
  } else if (has('skin', 'scrub', 'soap', 'exfoliation', 'sunburn', 'cleanse', 'psoriasis', 'body care')) {
    pillar = 'personal_care_education'
    category = 'skin_body_care'
    purpose = 'education'
    trust = 'use or product knowledge'
  } else if (has('gut', 'inflammation', 'blood pressure', 'joint pain', 'menstrual', 'bloating', 'weight management', 'sugar cravings', 'sleep')) {
    pillar = 'wellness_education'
    category = 'health_need_education'
    purpose = 'education'
    trust = 'wellness education'
  } else if (has('buy', 'shop', 'promo', 'discount', 'sale', 'bundle')) {
    pillar = 'commerce'
    category = 'promotion_or_conversion'
    purpose = 'conversion'
    trust = 'commercial offer'
  }

  const visual = postType === 'reel'
    ? 'short-form video or reel'
    : has('text that says', 'poster', 'magazine')
      ? 'text-led educational graphic'
      : 'product or lifestyle image'

  return { pillar, category, purpose, trust, visual }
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

  if (has('love', '😍', '❤️', 'please', 'send', 'dm', 'want', 'need')) sentiment = 'positive'
  if (has('price', 'mahal', 'expensive')) secondary = 'price_value'
  if (has('send me', 'send this', 'dm', 'link', 'where', 'buy', 'beli', 'order')) {
    primary = 'purchase_or_info_request'
    purchaseStage = 'consideration'
    purchaseSignal = 'request for post/link/product information'
  }
  if (has('love', '😍', '❤️', 'need', 'want')) emotional = 'positive emotional response'
  if (has('ingredient', 'natural', 'bpom', 'halal', 'safe', 'cocok')) trust = 'trust or suitability language'
  if (has('not', 'gak', 'ga ', 'bad', 'problem', 'complaint')) {
    if (!has('not just', 'not about')) {
      sentiment = 'mixed'
      complaint = 'general concern'
    }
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

function parsePostDetail(detail, fallback) {
  const rawLines = String(detail.innerText || '')
    .split(/\r?\n/)
    .map(normalizeText)
    .filter(Boolean)

  const account = fallback.account
  const dateLine = [...(detail.times || [])].map(normalizeText).reverse().find(Boolean)
  const visibleDate = dateLine || parseGridDate(fallback.img_alt).date
  const dateQuality = dateLine ? 'visible_post_time' : parseGridDate(fallback.img_alt).quality

  let caption = ''
  let captionStart = -1
  let captionEnd = -1
  const relDate = /^(?:\d+[smhdw]|\d+\s+(?:seconds?|minutes?|hours?|days?|weeks?)|[A-Z][a-z]+\s+\d{1,2})$/
  const username = /^[A-Za-z0-9._]{2,30}$/

  for (let i = 0; i < rawLines.length - 1; i += 1) {
    if (rawLines[i] === account && relDate.test(rawLines[i + 1])) {
      captionStart = i + 2
      break
    }
  }

  if (captionStart >= 0) {
    captionEnd = rawLines.length
    for (let j = captionStart; j < rawLines.length - 2; j += 1) {
      if (username.test(rawLines[j]) && relDate.test(rawLines[j + 1])) {
        captionEnd = j
        break
      }
      if (rawLines[j] === 'More posts from') {
        captionEnd = j
        break
      }
    }
    caption = rawLines.slice(captionStart, captionEnd).join('\n').trim()
  }

  const altText = (detail.imgAlts || []).concat(fallback.img_alt || '').filter(Boolean).join(' | ')
  if (!caption) caption = fallback.grid_post_type_hint === 'reel' ? normalizeText(fallback.img_alt) : 'not visible'

  const buttons = (detail.buttons || []).map(normalizeText).filter(Boolean)
  let likes = 'not visible'
  let comments = 'not visible'
  for (let i = 0; i < buttons.length - 3; i += 1) {
    if (buttons[i] === 'Like' && /^\d[\d,.kKmM]*$/.test(buttons[i + 1]) && buttons[i + 2] === 'Comment' && /^\d[\d,.kKmM]*$/.test(buttons[i + 3])) {
      likes = buttons[i + 1]
      comments = buttons[i + 3]
    }
  }

  const commentsRows = []
  let commentStart = captionEnd >= 0 ? captionEnd : captionStart + 1
  for (let i = Math.max(0, commentStart); i < rawLines.length - 2; i += 1) {
    if (!username.test(rawLines[i]) || !relDate.test(rawLines[i + 1])) continue
    const visibleDateForComment = rawLines[i + 1]
    const text = []
    i += 2
    while (i < rawLines.length) {
      if (rawLines[i] === 'Reply') break
      if (rawLines[i] === 'Like') break
      if (rawLines[i] === 'More posts from') break
      if (username.test(rawLines[i]) && relDate.test(rawLines[i + 1] || '')) {
        i -= 1
        break
      }
      if (!/^\d[\d,.kKmM]*$/.test(rawLines[i])) text.push(rawLines[i])
      i += 1
    }
    const commentText = text.join(' ').trim()
    if (commentText && !['Follow', 'Verified', 'Add a comment...'].includes(commentText)) {
      commentsRows.push({ date: visibleDateForComment, text: commentText })
    }
  }

  return { caption, hashtags: extractHashtags(`${caption} ${altText}`), visibleDate, dateQuality, likes, comments, commentsRows, altText }
}

function postRowFromEvidence(item, detailData) {
  const textForCoding = [detailData?.caption, item.img_alt].filter(Boolean).join(' ')
  const postType = item.grid_post_type_hint === 'reel' ? 'reel' : item.grid_post_type_hint
  const gridDate = parseGridDate(item.img_alt)
  const date = detailData?.visibleDate || gridDate.date
  const dateQuality = detailData?.dateQuality || gridDate.quality
  const caption = detailData?.caption || (postType === 'reel' ? normalizeText(item.img_alt) : 'not visible')
  const classification = classifyContent(textForCoding, postType)
  const keyMessage = firstUsefulSentence(caption === 'not visible' ? item.img_alt : caption)
  const observedNotes = [
    `Collected from normal browser-rendered Instagram UI on 2026-05-15.`,
    `Profile grid/post page visible URL: ${item.href}.`,
    item.img_alt ? `Visible accessibility/image alt or reel text: ${normalizeText(item.img_alt).slice(0, 500)}` : '',
    detailData ? 'Post page opened in browser for visible caption/date/metric/comment extraction.' : 'Post detail page was not opened; profile-grid visible data only.',
  ].filter(Boolean).join(' ')

  return {
    record_type: 'social_post',
    brand: item.brand,
    platform: 'Instagram',
    account: item.account,
    post_url: item.href,
    post_date: date,
    date_quality: dateQuality,
    post_type: postType,
    caption,
    hashtags: detailData?.hashtags || extractHashtags(item.img_alt),
    likes: detailData?.likes || 'not visible',
    comments: detailData?.comments || 'not visible',
    views: 'not visible',
    saves: 'not visible',
    shares: 'not visible',
    content_pillars: classification.pillar,
    content_category: classification.category,
    visual_style: classification.visual,
    key_message: keyMessage,
    strategic_purpose: classification.purpose,
    cta_type: /shop|buy|order|dm|send|link/i.test(textForCoding) ? 'shop_or_dm_request' : 'none visible',
    trust_signal_used: classification.trust,
    audience_reaction_notes: detailData?.commentsRows?.length ? `${detailData.commentsRows.length} visible comments captured from post page.` : 'No visible comments captured for this row.',
    observed_fact_notes: observedNotes,
    interpretation_notes: `Coder categorized from visible caption/image text only; hidden metrics or non-visible fields were not inferred.`,
    why_engagement_likely_happened: classification.purpose === 'education' ? 'Educational or need-based topic likely supports saves/shares or question comments.' : '',
  }
}

function commentRowsFromDetail(item, postRow, detailData) {
  return (detailData.commentsRows || []).map(comment => {
    const c = classifyComment(comment.text)
    return {
      record_type: 'social_comment',
      brand: item.brand,
      platform: 'Instagram',
      account: item.account,
      source_url: item.href,
      product_url: '',
      review_url: '',
      source_post_url: item.href,
      product_or_post: postRow.key_message || item.href,
      date: comment.date,
      date_quality: 'relative_visible',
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
      observed_fact_notes: 'Visible public Instagram comment text; commenter identity intentionally not recorded.',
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
      }, Number(process.env.CDP_METHOD_TIMEOUT_MS || 15000))
    })
  }
}

async function getPageWebSocket() {
  const pages = await fetch(`${CDP_HTTP}/json/list`).then(res => res.json())
  const page = pages.find(item => item.type === 'page')
  if (!page) throw new Error('No Chrome page target available through CDP.')
  return page.webSocketDebuggerUrl.replace('ws://127.0.0.1:9222', CDP_HTTP.replace(/^http/, 'ws'))
}

async function evaluate(client, expression) {
  const result = await client.send('Runtime.evaluate', {
    expression,
    awaitPromise: true,
    returnByValue: true,
  })
  if (result.exceptionDetails) throw new Error(result.exceptionDetails.text || 'Runtime evaluation failed')
  return result.result.value
}

async function navigate(client, url) {
  if (NAVIGATION_METHOD === 'location') {
    await client.send('Runtime.evaluate', {
      expression: `(() => { setTimeout(() => { window.location.href = ${JSON.stringify(url)} }, 0); return true })()`,
      awaitPromise: false,
      returnByValue: true,
    })
    await sleep(6500)
    return
  }
  await client.send('Page.navigate', { url })
  await sleep(5500)
}

async function collectProfileLinks(client, target) {
  await navigate(client, `https://www.instagram.com/${target.account}/`)
  const seen = new Map()
  let stagnant = 0
  let lastCount = 0

  for (let i = 0; i < 48 && seen.size < target.maxPosts && stagnant < 8; i += 1) {
    const links = await evaluate(client, `(() => {
      const brand = ${JSON.stringify(target.brand)};
      const account = ${JSON.stringify(target.account)};
      const main = document.querySelector('main');
      if (!main) return [];
      return [...main.querySelectorAll('a[href]')]
        .map(a => {
          const href = new URL(a.getAttribute('href'), location.origin).href.split('?')[0].replace(/\\/?$/, '/');
          const isPost = /instagram\\.com\\/[A-Za-z0-9_.-]+\\/(p|reel)\\//.test(href) || /instagram\\.com\\/(p|reel)\\//.test(href);
          if (!isPost) return null;
          const imgAlts = [...a.querySelectorAll('img')].map(img => img.alt).filter(Boolean);
          const label = a.getAttribute('aria-label') || a.innerText || '';
          const combined = [label, ...imgAlts].join(' ');
          const postType = href.includes('/reel/') ? 'reel' : (combined.includes('Carousel') ? 'carousel_or_image' : 'image_or_carousel');
          return { brand, account, href, grid_label: label.trim(), img_alt: imgAlts.join(' | '), grid_post_type_hint: postType };
        })
        .filter(Boolean);
    })()`)

    for (const item of links) if (!seen.has(item.href)) seen.set(item.href, item)
    stagnant = seen.size === lastCount ? stagnant + 1 : 0
    lastCount = seen.size
    await evaluate(client, '(() => { window.scrollBy(0, Math.floor(window.innerHeight * 1.15)); return true })()')
    await sleep(SLOW_MS)
  }

  return [...seen.values()].slice(0, target.maxPosts)
}

async function collectPostDetail(client, item) {
  await navigate(client, item.href)
  return evaluate(client, `(() => {
    const main = document.querySelector('main');
    if (!main) return { innerText: '', times: [], imgAlts: [], buttons: [] };
    return {
      innerText: main.innerText || '',
      times: [...main.querySelectorAll('time')].map(t => t.innerText || t.textContent || '').filter(Boolean),
      imgAlts: [...main.querySelectorAll('img')].map(img => img.alt || '').filter(Boolean),
      buttons: [...main.querySelectorAll('button, [role="button"]')].map(el => (el.innerText || el.getAttribute('aria-label') || '').trim()).filter(Boolean),
    };
  })()`)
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
    if (!evidencePath) throw new Error('DETAILS_ONLY=1 requires LINKS_FILE=/path/to/instagram_visible_dom.json')
    const evidence = JSON.parse(fs.readFileSync(evidencePath, 'utf8'))
    allLinks.push(...(evidence.links || []))
    profileSummaries.push(...(evidence.profileSummaries || []))
  } else {
    for (const target of PROFILE_TARGETS) {
      const links = await collectProfileLinks(client, target)
      allLinks.push(...links)
      profileSummaries.push({ account: target.account, requested: target.maxPosts, collected: links.length })
      console.log(`profile ${target.account}: ${links.length}`)
      await sleep(2000)
    }
  }

  const uniqueLinks = [...new Map(allLinks.map(item => [item.href, item])).values()]
  const details = new Map()
  const existingCommentLines = existingCommentSignatures(COMMENTS_CSV)
  const newCommentSigs = new Set()
  const incrementalCommentRows = []
  if (!PROFILE_ONLY) {
    const detailQueue = []
    for (const target of PROFILE_TARGETS) {
      detailQueue.push(...uniqueLinks.filter(item => item.account === target.account).slice(0, target.detailPosts))
    }
    if (DETAILS_SKIP_PAGES > 0) {
      detailQueue.splice(0, DETAILS_SKIP_PAGES)
    }
    if (DETAILS_MAX_PAGES > 0) {
      detailQueue.splice(DETAILS_MAX_PAGES)
    }

    let capturedCommentCount = 0
    for (const item of detailQueue) {
      try {
        const rawDetail = await collectPostDetail(client, item)
        const parsed = parsePostDetail(rawDetail, item)
        details.set(item.href, parsed)
        capturedCommentCount += parsed.commentsRows.length
        const postRow = postRowFromEvidence(item, parsed)
        const newRows = []
        for (const commentRow of commentRowsFromDetail(item, postRow, parsed)) {
          const sig = `${commentRow.source_post_url}|${commentRow.text}`
          if (existingCommentLines.has(sig) || newCommentSigs.has(sig)) continue
          newCommentSigs.add(sig)
          newRows.push(commentRow)
        }
        appendRows(COMMENTS_CSV, COMMENTS_COLUMNS, newRows)
        incrementalCommentRows.push(...newRows)
        console.log(`detail ${item.account} ${item.href}: comments=${parsed.commentsRows.length}, appended=${newRows.length}`)
        if (capturedCommentCount >= COMMENT_TARGET) break
      } catch (error) {
        console.warn(`detail failed ${item.href}: ${error.message}`)
      }
      await sleep(1500)
    }
  }

  const existingPostUrls = existingFieldValues(SOCIAL_CSV, 'post_url')
  const postRows = []
  const commentRows = incrementalCommentRows

  for (const item of uniqueLinks) {
    const detailData = details.get(item.href)
    const postRow = postRowFromEvidence(item, detailData)
    if (!existingPostUrls.has(item.href)) postRows.push(postRow)
  }

  appendRows(SOCIAL_CSV, SOCIAL_POST_COLUMNS, postRows)

  const stamp = new Date().toISOString().replace(/[:.]/g, '-')
  const evidence = {
    collected_at: new Date().toISOString(),
    source: 'normal browser-rendered Instagram UI via manually authenticated Chrome CDP session',
    guardrails: 'No password, cookies, storage state, private content, hidden endpoints or anti-bot bypass used.',
    profileSummaries,
    unique_profile_links: uniqueLinks.length,
    detail_pages_opened: details.size,
    appended_social_post_rows: postRows.length,
    appended_social_comment_rows: commentRows.length,
    links: uniqueLinks,
  }
  fs.writeFileSync(path.join(EVIDENCE_DIR, `instagram_visible_dom_${stamp}.json`), JSON.stringify(evidence, null, 2), 'utf8')

  console.log(JSON.stringify({
    profileSummaries,
    uniqueProfileLinks: uniqueLinks.length,
    detailPagesOpened: details.size,
    appendedSocialPostRows: postRows.length,
    appendedSocialCommentRows: commentRows.length,
  }, null, 2))
}

main().catch(error => {
  console.error(error)
  process.exit(1)
})

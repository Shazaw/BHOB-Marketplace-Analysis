import fs from 'node:fs'
import path from 'node:path'

const ROOT = process.cwd()
const CDP_HTTP = process.env.CDP_HTTP || 'http://172.25.176.1:9223'
const EVIDENCE_DIR = path.join(ROOT, '05_intermediate_evidence/shopee_visible')
const MAX_LINKS = Number(process.env.MAX_LINKS || 60)
const ONLY_BRAND = process.env.ONLY_BRAND || ''

const TARGETS = [
  { brand: 'BHOB', account: 'bumiherbs.oditibali', shopUrl: 'https://shopee.co.id/bumiherbs.oditibali' },
  { brand: 'Sensatia Botanicals', account: 'sensatiabotanicals', shopUrl: 'https://shopee.co.id/sensatiabotanicals' },
  { brand: 'Utama Spice', account: 'utamaspiceofficial', shopUrl: 'https://shopee.co.id/utamaspiceofficial' },
  { brand: 'The Body Shop Indonesia', account: 'thebodyshopofficial', shopUrl: 'https://shopee.co.id/thebodyshopofficial' },
]

function sleep(ms) { return new Promise(resolve => setTimeout(resolve, ms)) }
function normalizeShopeeUrl(url) { return String(url || '').split('?')[0].replace(/\/?$/, '') }

class CDPClient {
  constructor(wsUrl) { this.wsUrl = wsUrl; this.nextId = 1; this.pending = new Map() }
  connect() { return new Promise((resolve, reject) => { this.ws = new WebSocket(this.wsUrl); this.ws.onopen = resolve; this.ws.onerror = event => reject(new Error(event.message || 'WebSocket error')); this.ws.onmessage = event => { const message = JSON.parse(event.data); if (!message.id) return; const pending = this.pending.get(message.id); if (!pending) return; this.pending.delete(message.id); message.error ? pending.reject(new Error(message.error.message || JSON.stringify(message.error))) : pending.resolve(message.result) } }) }
  send(method, params = {}) { const id = this.nextId++; this.ws.send(JSON.stringify({ id, method, params })); return new Promise((resolve, reject) => { this.pending.set(id, { resolve, reject }); setTimeout(() => { if (this.pending.has(id)) { this.pending.delete(id); reject(new Error(`CDP timeout: ${method}`)) } }, Number(process.env.CDP_METHOD_TIMEOUT_MS || 45000)) }) }
  close() { if (this.ws && this.ws.readyState === WebSocket.OPEN) this.ws.close() }
}

async function getPageWebSocket() {
  const pages = await fetch(`${CDP_HTTP}/json/list`).then(res => res.json())
  const page = pages.find(item => item.type === 'page')
  if (!page) throw new Error('No Chrome page target available through CDP.')
  return page.webSocketDebuggerUrl.replace(/^ws:\/\/[^/]+/, CDP_HTTP.replace(/^http/, 'ws').replace(/\/$/, ''))
}

async function evaluate(client, expression) {
  const result = await client.send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })
  if (result.exceptionDetails) throw new Error(result.exceptionDetails.exception?.description || result.exceptionDetails.text || 'Runtime evaluation failed')
  return result.result.value
}

async function navigate(client, url) {
  await client.send('Runtime.evaluate', { expression: `(() => { setTimeout(() => { location.href = ${JSON.stringify(url)} }, 0); return true })()`, awaitPromise: false, returnByValue: true })
  await sleep(Number(process.env.SHOPEE_NAV_WAIT_MS || 20000))
}

async function extractVisibleProductLinks(client) {
  return evaluate(client, String.raw`(() => {
    const clean = value => String(value || '').replace(/\u00a0/g, ' ').replace(/[ \t]+/g, ' ').trim();
    return [...document.querySelectorAll('a[href]')]
      .map(a => ({ href: new URL(a.getAttribute('href'), location.origin).href.split('?')[0].replace(/\/?$/, ''), text: clean(a.innerText || a.textContent || '').slice(0, 220) }))
      .filter(row => /-i\.\d+\.\d+/.test(row.href));
  })()`)
}

async function scrollAndCollectCurrentPage(client, seen) {
  for (let i = 0; i < 42 && seen.size < MAX_LINKS; i += 1) {
    await evaluate(client, '(() => { window.scrollBy(0, Math.floor(window.innerHeight * 0.85)); return true })()')
    await sleep(700)
    const rows = await extractVisibleProductLinks(client)
    for (const row of rows) if (!seen.has(normalizeShopeeUrl(row.href))) seen.set(normalizeShopeeUrl(row.href), row)
  }
}

async function collectLinks(client, target) {
  await navigate(client, `${target.shopUrl}#product_list`)
  await evaluate(client, String.raw`(() => { document.querySelector('a[href*="product_list"]')?.click(); return true })()`)
  await sleep(3000)

  const seen = new Map()
  await scrollAndCollectCurrentPage(client, seen)

  await sleep(5000)
  const finalRows = await extractVisibleProductLinks(client)
  for (const row of finalRows) if (!seen.has(normalizeShopeeUrl(row.href))) seen.set(normalizeShopeeUrl(row.href), row)

  if (seen.size < MAX_LINKS) {
    const collectionUrls = await evaluate(client, String.raw`(() => [...new Set([...document.querySelectorAll('a[href*="shopCollection"]')]
      .map(a => new URL(a.getAttribute('href'), location.origin).href)
      .filter(href => href.includes('#product_list')))])()`)
    for (const collectionUrl of collectionUrls.slice(0, 8)) {
      await navigate(client, collectionUrl)
      await sleep(2500)
      await scrollAndCollectCurrentPage(client, seen)
      if (seen.size >= MAX_LINKS) break
    }
  }

  const status = await evaluate(client, String.raw`(() => { const body = document.body?.innerText || ''; return { url: location.href, title: document.title, captcha: /verify to continue|slide to complete|captcha/i.test(body), bodyLength: body.length } })()`)
  return { status, links: [...seen.values()].slice(0, MAX_LINKS) }
}

async function main() {
  fs.mkdirSync(EVIDENCE_DIR, { recursive: true })
  const client = new CDPClient(await getPageWebSocket())
  await client.connect()
  await client.send('Runtime.enable')
  const output = {}
  const summaries = []
  for (const target of TARGETS.filter(target => !ONLY_BRAND || target.account === ONLY_BRAND || target.brand === ONLY_BRAND)) {
    const result = await collectLinks(client, target)
    output[target.account] = result.links
    summaries.push({ brand: target.brand, account: target.account, count: result.links.length, status: result.status })
    console.log(`${target.account}: ${result.links.length}`)
    if (result.status.captcha) break
  }
  const stamp = new Date().toISOString().replace(/[:.]/g, '-')
  const outputPath = path.join(EVIDENCE_DIR, `shopee_product_links_${stamp}.json`)
  fs.writeFileSync(outputPath, JSON.stringify(output, null, 2), 'utf8')
  console.log(JSON.stringify({ outputPath, summaries }, null, 2))
  client.close()
}

main().catch(error => { console.error(error); process.exit(1) })

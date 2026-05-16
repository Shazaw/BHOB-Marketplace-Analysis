import fs from 'node:fs'
import path from 'node:path'

const ROOT = process.cwd()
const COMMENTS_CSV = path.join(ROOT, '01_outputs/final_datasets/BHOB_raw_comments_reviews_template.csv')
const BACKUP_DIR = path.join(ROOT, '05_intermediate_evidence/shopee_visible')

function parseCsv(text) {
  const rows = []
  let row = []
  let cell = ''
  let quoted = false

  for (let i = 0; i < text.length; i += 1) {
    const char = text[i]
    if (quoted) {
      if (char === '"' && text[i + 1] === '"') {
        cell += '"'
        i += 1
      } else if (char === '"') quoted = false
      else cell += char
    } else if (char === '"') quoted = true
    else if (char === ',') {
      row.push(cell)
      cell = ''
    } else if (char === '\n') {
      row.push(cell)
      rows.push(row)
      row = []
      cell = ''
    } else if (char !== '\r') cell += char
  }

  if (cell || row.length) {
    row.push(cell)
    rows.push(row)
  }
  return rows
}

function csvEscape(value) {
  const text = value == null ? '' : String(value)
  return /[",\n\r]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text
}

function normalizeText(value) {
  return String(value || '').replace(/\u00a0/g, ' ').replace(/[ \t]+/g, ' ').replace(/\n{3,}/g, '\n\n').trim()
}

const COMMON_FINAL_WORDS = new Set([
  'aman', 'bagus', 'banget', 'banyak', 'baik', 'bonusnya', 'cocok', 'cepat', 'deskripsi', 'dipakai', 'fragrance',
  'jakarta', 'kasih', 'kulit', 'mantap', 'menurutku', 'menyegarkan', 'nyengat', 'pastinya', 'produk', 'rambutnya',
  'recommended', 'seller', 'sensatia', 'sensitif', 'terimakasih', 'thanks', 'tengkuyyy', 'wangi', 'worth',
])

function tokenWithoutTerminalPunctuation(token) {
  return String(token || '').replace(/[.,!?;:)+\]]+$/g, '')
}

function looksLikeStrictUsername(token) {
  const clean = tokenWithoutTerminalPunctuation(token)
  return /^[A-Za-z][A-Za-z0-9_.-]{4,35}$/.test(clean) && (/[0-9_]/.test(clean) || clean.includes('.') || clean.includes('*'))
}

function looksLikePlainTrailingUsername(token, beforeToken) {
  const clean = tokenWithoutTerminalPunctuation(token)
  if (!/^[a-z]{6,30}$/.test(clean)) return false
  if (COMMON_FINAL_WORDS.has(clean)) return false
  return /[.!?:]|[\u{1F300}-\u{1FAFF}]/u.test(beforeToken)
}

function stripTrailingUsernameToken(value) {
  const parts = normalizeText(value).split(/\s+/).filter(Boolean)
  if (!parts.length) return ''
  const last = parts.at(-1)
  if (parts.length === 1 && (looksLikeStrictUsername(last) || /^[a-z][a-z0-9_.-]{5,35}$/.test(tokenWithoutTerminalPunctuation(last)))) return ''
  const before = parts.slice(Math.max(0, parts.length - 6), -1).join(' ')
  if (looksLikeStrictUsername(last) || looksLikePlainTrailingUsername(last, before)) {
    return parts.slice(0, -1).join(' ').trim()
  }
  return parts.join(' ')
}

function cleanShopeeText(value) {
  return stripTrailingUsernameToken(normalizeText(value)
    .replace(/(?:^|\s+)(?:Seller'?s Response|Seller Response|Balasan Penjual)\s*:.*$/is, '')
    .replace(/(?:^|\s+)\d{1,2}:\d{2}(?:\s+[A-Za-z0-9_.-]*\*{2,}[A-Za-z0-9_.-]*|\s+[A-Za-z0-9_.-]{2,40})?(?:\s+Repeat Purchase)?\s*$/gi, '')
    .replace(/(?:^|\s+)\d{1,2}:\d{2}\s*$/g, '')
    .replace(/\s+\b[A-Za-z0-9_.-]*\*{2,}[A-Za-z0-9_.-]*\b$/g, '')
    .trim())
}

function shouldDropShopeeRow(row, idx) {
  const text = normalizeText(row[idx.text])
  if (/^(?:Response Time|Products|Product Specifications)\b/i.test(text)) return 'product_spec_text'
  if (/Shopee Privacy Policy|Customer Service|Country & Region|About Shopee|Seller Centre|Flash Deals|FROM THE SAME SHOP|YOU MAY ALSO LIKE/i.test(text)) return 'footer_or_recommendation_text'
  if (/^(?:Seller'?s Response|Seller Response|Balasan Penjual)\s*:/i.test(text)) return 'seller_response_only'
  if (/^[A-Za-z0-9_.-]*\*{2,}[A-Za-z0-9_.-]*$/.test(text)) return 'masked_username_only'
  if (!text) return 'empty_text'
  return ''
}

function main() {
  fs.mkdirSync(BACKUP_DIR, { recursive: true })
  const stamp = new Date().toISOString().replace(/[:.]/g, '-')
  const backupPath = path.join(BACKUP_DIR, `BHOB_raw_comments_reviews_before_shopee_cleanup_${stamp}.csv`)
  fs.copyFileSync(COMMENTS_CSV, backupPath)

  const records = parseCsv(fs.readFileSync(COMMENTS_CSV, 'utf8'))
  const header = records[0]
  const idx = Object.fromEntries(header.map((column, index) => [column, index]))
  const kept = [header]
  const seenShopee = new Set()
  const summary = { backupPath, inputRows: records.length - 1, outputRows: 0, dropped: {}, cleanedTextRows: 0, droppedDuplicates: 0 }

  for (const original of records.slice(1)) {
    if (!original.length || original.every(cell => !cell)) continue
    const row = [...original]
    while (row.length < header.length) row.push('')

    const isShopeeReview = row[idx.record_type] === 'marketplace_review' && row[idx.platform] === 'Shopee'
    if (isShopeeReview) {
      const dropReason = shouldDropShopeeRow(row, idx)
      if (dropReason) {
        summary.dropped[dropReason] = (summary.dropped[dropReason] || 0) + 1
        continue
      }

      const cleaned = cleanShopeeText(row[idx.text])
      if (!cleaned || /^[A-Za-z0-9_.-]*\*{2,}[A-Za-z0-9_.-]*$/.test(cleaned)) {
        summary.dropped.empty_after_cleaning = (summary.dropped.empty_after_cleaning || 0) + 1
        continue
      }
      if (cleaned !== row[idx.text]) {
        row[idx.text] = cleaned
        summary.cleanedTextRows += 1
      }
      row[idx.observed_fact_notes] = normalizeText(row[idx.observed_fact_notes]).replace(/\s+/g, ' ')

      const signature = `${row[idx.product_url]}|${normalizeText(row[idx.text])}`
      if (seenShopee.has(signature)) {
        summary.droppedDuplicates += 1
        continue
      }
      seenShopee.add(signature)
    }

    kept.push(row.slice(0, header.length))
  }

  summary.outputRows = kept.length - 1
  fs.writeFileSync(COMMENTS_CSV, `${kept.map(row => row.map(csvEscape).join(',')).join('\n')}\n`, 'utf8')
  console.log(JSON.stringify(summary, null, 2))
}

main()

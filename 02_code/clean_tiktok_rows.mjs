import fs from 'node:fs'
import path from 'node:path'

const ROOT = process.cwd()
const FILES = [
  path.join(ROOT, '01_outputs/final_datasets/BHOB_raw_social_posts_template.csv'),
  path.join(ROOT, '01_outputs/final_datasets/BHOB_raw_comments_reviews_template.csv'),
]
const BACKUP_DIR = path.join(ROOT, '05_intermediate_evidence/tiktok_visible')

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
      } else if (char === '"') {
        quoted = false
      } else {
        cell += char
      }
    } else if (char === '"') {
      quoted = true
    } else if (char === ',') {
      row.push(cell)
      cell = ''
    } else if (char === '\n') {
      row.push(cell)
      rows.push(row)
      row = []
      cell = ''
    } else if (char !== '\r') {
      cell += char
    }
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

function writeCsv(filePath, rows) {
  fs.writeFileSync(filePath, `${rows.map(row => row.map(csvEscape).join(',')).join('\n')}\n`, 'utf8')
}

fs.mkdirSync(BACKUP_DIR, { recursive: true })
const stamp = new Date().toISOString().replace(/[:.]/g, '-')
const results = []

for (const filePath of FILES) {
  const text = fs.readFileSync(filePath, 'utf8')
  const rows = parseCsv(text)
  const header = rows[0] || []
  const platformIdx = header.indexOf('platform')
  if (platformIdx < 0) throw new Error(`Missing platform column in ${filePath}`)

  const backupPath = path.join(BACKUP_DIR, `pre_tiktok_cleanup_${stamp}_${path.basename(filePath)}`)
  fs.copyFileSync(filePath, backupPath)

  const kept = [header]
  let removed = 0
  for (const row of rows.slice(1)) {
    if (row[platformIdx] === 'TikTok') {
      removed += 1
      continue
    }
    kept.push(row)
  }
  writeCsv(filePath, kept)
  results.push({ filePath, backupPath, beforeRows: rows.length - 1, afterRows: kept.length - 1, removed })
}

console.log(JSON.stringify(results, null, 2))

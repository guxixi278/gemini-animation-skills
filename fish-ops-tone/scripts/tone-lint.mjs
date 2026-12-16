#!/usr/bin/env node
/**
 * 零依赖轻量语气自检脚本（可选工具）
 * 用于检查中文草稿中的：
 *   1. 结构腔扎堆（100 字窗口内是否轮换 ≥2 种 AI 高频句式）
 *   2. 微标记密度（关系词 / 留白词 / 加强词）
 *   3. 常见书面语病与「吧/就」句尾误用提示
 *
 * 用法：
 *   node scripts/tone-lint.mjs "要检查的中文文本"
 *   echo "文本" | node scripts/tone-lint.mjs
 */

import fs from 'node:fs'

const FRAMES = [
  { id: 'not_but', name: '不是…而是…', re: /不是[^，。！？\n]{1,30}而是/g },
  { id: 'most_is', name: '最…的是', re: /最[^，。！？\n]{1,12}的是/g },
  { id: 'first_then', name: '先…再…', re: /先[^，。！？\n]{1,20}再/g },
  { id: 'em_dash', name: '破折号解释', re: /——[^——\n]{2,40}/g },
  { id: 'more_more', name: '越…越…', re: /越[^，。！？\n]{1,12}越/g },
]

const MARKS = {
  relate: ['也', '还', '反正'],
  hedge: ['好像', '应该', '感觉', '可能', '估计'],
  intensify: ['根本', '全都', '简直', '特别', '贼', '巨', '竟然', '到底', '明明'],
}

const F5_PATTERNS = [
  { name: '通过…使…（可能缺主语）', re: /(?:通过|经过|由于)[^。！？\n]{2,30}使/g },
  { name: '防止…不…（否定叠加）', re: /(?:防止|避免)[^，。！？\n]{1,20}不再?/g },
  { name: '原因是…造成的（句式杂糅）', re: /原因是[^。！？\n]{1,30}造成的/g },
  { name: '句尾挂「就」（口语病句）', re: /[\u4e00-\u9fa5]就[。！？!?]?$/gm },
]

function stripProtected(text) {
  return String(text ?? '')
    .replace(/```[\s\S]*?```/g, '')
    .replace(/`[^`\n]+`/g, '')
    .replace(/https?:\/\/\S+/g, '')
    .split('\n')
    .filter((line) => !/^\s*(?:#{1,6}\s|[-*+]\s|\d+\.\s|\||>)/.test(line))
    .join('\n')
}

function analyze(raw) {
  const clean = stripProtected(raw)
  const chars = clean.replace(/\s+/g, '').length
  if (!chars) {
    return { chars: 0, note: '无需要检查的正文（可能全在保护区）' }
  }

  const hits = []
  for (const f of FRAMES) {
    for (const m of clean.matchAll(f.re)) {
      hits.push({ id: f.id, name: f.name, at: m.index ?? 0, span: m[0] })
    }
  }
  hits.sort((a, b) => a.at - b.at)

  let maxDistinct = 0
  let clusterTypes = []
  for (let i = 0; i < hits.length; i += 1) {
    const start = hits[i].at
    const win = hits.filter((h) => h.at >= start && h.at < start + 100)
    const types = [...new Set(win.map((h) => h.name))]
    if (types.length > maxDistinct) {
      maxDistinct = types.length
      clusterTypes = types
    }
  }

  const countGroup = (words) => words.reduce((sum, w) => sum + (clean.match(new RegExp(w, 'g')) || []).length, 0)
  const relate = countGroup(MARKS.relate)
  const hedge = countGroup(MARKS.hedge)
  const intensify = countGroup(MARKS.intensify)

  const warnings = []
  if (maxDistinct >= 2) {
    warnings.push(`100 字窗口内出现 ${maxDistinct} 种结构腔（${clusterTypes.join(' / ')}），建议用三问法拆掉多余框架`)
  }
  if (chars >= 80 && hedge === 0) {
    warnings.push('留白词（好像/应该/感觉/可能/估计）为 0，读起来可能偏硬，像在下判词')
  }
  for (const p of F5_PATTERNS) {
    const m = clean.match(p.re)
    if (m?.length) warnings.push(`命中疑似病句「${p.name}」：${m[0]}`)
  }

  return {
    chars,
    structureHits: hits.map((h) => `${h.name}(${h.span})`),
    maxDistinctIn100Chars: maxDistinct,
    marks: { relate, hedge, intensify },
    warnings,
  }
}

async function main() {
  let input = process.argv.slice(2).join(' ').trim()
  if (!input && !process.stdin.isTTY) {
    input = fs.readFileSync(0, 'utf8').trim()
  }
  if (!input) {
    console.error('用法: node scripts/tone-lint.mjs "要检查的文本"')
    process.exit(2)
  }
  console.log(JSON.stringify(analyze(input), null, 2))
}

main()

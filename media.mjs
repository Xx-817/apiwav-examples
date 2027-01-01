// Node.js 20+. A quote is free. --generate N authorizes exactly N US cents.
import { randomUUID } from 'node:crypto'
import { setTimeout as sleep } from 'node:timers/promises'

const samples = {
  image: {
    model: 'gpt-image-2', resolution: '1K', ratio: '1:1',
    prompt: 'A tiny lighthouse on a porcelain teacup island, painted in gouache.'
  },
  video: {
    model: 'seedance-2.6', resolution: '720p', ratio: '16:9', duration: 6,
    prompt: 'A slow camera glide over a moonlit bay as a lighthouse beam sweeps over the waves.'
  }
}

async function request(path, body, headers = {}) {
  const res = await fetch('https://api.apiwav.com/v1/' + path, {
    method: body ? 'POST' : 'GET',
    headers: {
      Authorization: 'Bearer ' + process.env.APIWAV_API_KEY,
      'Content-Type': 'application/json',
      ...headers
    },
    body: JSON.stringify(body),
    redirect: 'error',
    signal: AbortSignal.timeout(60_000)
  })
  if (!res.ok) throw Error('HTTP ' + res.status + ' on ' + path)
  const seconds = Number(res.headers.get('Retry-After'))
  return { ...await res.json(), delay: Math.max(5, seconds || 5) }
}

async function main() {
  const [kind, ...args] = process.argv.slice(2)
  if (!Object.hasOwn(samples, kind) || (args.length &&
      (args.length !== 2 || args[0] !== '--generate' || !/^[1-9]\d*$/.test(args[1])))) {
    throw Error('Usage: node media.mjs image|video [--generate N]')
  }
  if (!process.env.APIWAV_API_KEY?.trim()) throw Error('Set APIWAV_API_KEY first.')

  const body = samples[kind]
  const quote = await request('media/quotes', body)
  const credits = quote.amount_cents
  if (quote.currency !== 'USD' || !Number.isSafeInteger(credits) || credits < 1 ||
      !/^\d+$/.test(String(quote.revision))) throw Error('Unexpected quote.')
  console.log(body.model, 'USD', (credits / 100).toFixed(2), '· amount_cents:', credits)
  if (!args.length) return
  if (String(credits) !== args[1]) throw Error('Price mismatch. No job submitted.')

  // Each run creates a new order. Check your task log if submission is interrupted.
  const idempotencyKey = randomUUID()
  console.log('Idempotency key:', idempotencyKey)
  let task = await request(kind + 's/generations', body, {
    'Idempotency-Key': idempotencyKey,
    'X-Price-Revision': String(quote.revision)
  })
  console.log('Task:', task.id)
  for (let i = 0; i < 60 && ['pending', 'submitting'].includes(task.status); i++) {
    if (task.delay > 60) break
    await sleep(task.delay * 1000)
    task = await request('tasks/' + encodeURIComponent(task.id))
  }
  if (task.status !== 'succeeded') {
    console.log('Status:', task.status, 'Check your task log later. Do not resubmit.')
    return
  }
  const url = task.data?.[0]?.url
  if (process.stdout.isTTY && url?.startsWith('https://')) console.log('Private result:', url)
  else console.log('Ready. Open your ApiWav dashboard to view the result.')
}

main().catch(error => {
  console.error(error.message)
  process.exitCode = 1
})

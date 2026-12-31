// Node.js 20+. Only --send makes a billable request.
import { randomUUID } from 'node:crypto'
import { createInterface } from 'node:readline'
import { Readable } from 'node:stream'

const base = 'https://api.apiwav.com/v1'
const model = 'gpt-6.3-astra'

async function chat() {
  const key = process.env.APIWAV_API_KEY?.trim()
  if (!key) throw new Error('Set APIWAV_API_KEY to a key with text access.')
  const headers = { Authorization: `Bearer ${key}` }

  // The free model lookup returns the current price revision for this key.
  const catalog = await fetch(base + '/models', {
    headers, redirect: 'error', signal: AbortSignal.timeout(15000)
  })
  if (!catalog.ok) throw new Error(`Model lookup failed (HTTP ${catalog.status}).`)
  const { data } = await catalog.json()
  const rate = data.find(m => m.type === 'text' && m.id === model)
  if (!rate?.revision) throw new Error(`${model} is unavailable for this key.`)

  const reply = await fetch(base + '/chat/completions', {
    method: 'POST', redirect: 'error', signal: AbortSignal.timeout(120000),
    headers: {
      ...headers, 'Content-Type': 'application/json',
      'X-Price-Revision': rate.revision, 'Idempotency-Key': randomUUID()
    },
    body: JSON.stringify({
      model, messages: [{ role: 'user', content: 'Explain an API in one short sentence.' }],
      max_tokens: 512, stream: true, stream_options: { include_usage: true }
    })
  })
  const id = reply.headers.get('X-Request-Id')
  if (id) console.error('Request ID:', id)
  if (!reply.ok) throw new Error(`Chat failed (HTTP ${reply.status}).`)

  const lines = createInterface({ input: Readable.fromWeb(reply.body), crlfDelay: Infinity })
  let receipt
  for await (const line of lines) {
    if (!line.startsWith('data:')) continue // Skip heartbeats and empty lines.
    const payload = line.slice(5).trim()
    if (payload === '[DONE]') {
      if (receipt?.lumio?.credits == null) break
      const { prompt_tokens, completion_tokens } = receipt.usage
      console.log(`\nInput: ${prompt_tokens}  Output: ${completion_tokens}  Credits: ${receipt.lumio.credits}`)
      return
    }
    const event = JSON.parse(payload)
    if (event.error) throw new Error(`Chat stopped: ${event.error}`)
    if (event.usage) receipt = event
    const text = event.choices?.[0]?.delta?.content
    if (text) process.stdout.write(text)
  }
  throw new Error('Incomplete stream or missing usage receipt.')
}

if (process.argv.length === 3 && process.argv[2] === '--send') {
  try {
    await chat()
  } catch (error) {
    console.error(error.message, 'Check your usage log before retrying.')
    process.exitCode = 1
  }
} else {
  console.log('No request sent. Run node chat.mjs --send to spend credits.')
}

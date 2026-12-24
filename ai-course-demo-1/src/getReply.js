import { fallbackReply } from './demoData.js'

// Words too common to tell us what a question is about.
const commonWords = new Set(
  'a an and are can do does for get have how i in is it me my of on or the this to want was what when where will with you your'.split(' '),
)

// Different words for the same thing.
const sameMeaning = {
  refund: 'return',
  exchange: 'return',
  track: 'order',
  tracking: 'order',
  parcel: 'order',
  package: 'order',
  arrive: 'order',
  move: 'address',
  moved: 'address',
}

function importantWords(text) {
  const words = text.toLowerCase().match(/[\p{L}\p{M}\p{N}]+/gu) ?? []
  return new Set(
    words
      .filter((word) => !commonWords.has(word))
      .map((word) => word.replace(/([^s])s$/, '$1'))
      .map((word) => sameMeaning[word] ?? word),
  )
}

// Finds the FAQ whose question shares the most words with the message.
// This is simple word matching, not AI.
export function getReply(message, faqs) {
  const asked = importantWords(message)
  let best = null
  let bestScore = 0

  for (const faq of faqs) {
    const score = [...importantWords(faq.question)].filter((word) =>
      asked.has(word),
    ).length
    if (score > bestScore) {
      best = faq
      bestScore = score
    }
  }

  return best ? best.answer : fallbackReply
}

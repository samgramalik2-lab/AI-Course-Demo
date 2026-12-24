import { useEffect, useRef, useState } from 'react'
import { sampleFaqs, welcomeMessage } from './demoData.js'
import { getReply } from './getReply.js'
import HolidayEffects from './HolidayEffects.jsx'
import { loadFaqs } from './supabase.js'

const cardsAtFirst = 6

// From July onwards, wish people well for the year ahead.
const today = new Date()
const newYear = today.getFullYear() + (today.getMonth() >= 6 ? 1 : 0)

export default function App() {
  const [faqs, setFaqs] = useState([])
  const [status, setStatus] = useState('Loading FAQs...')
  const [messages, setMessages] = useState([
    { from: 'sahaay', text: welcomeMessage },
  ])
  const [draft, setDraft] = useState('')
  const [search, setSearch] = useState('')
  const [showAll, setShowAll] = useState(false)
  const [holiday, setHoliday] = useState(false)
  const [greeting, setGreeting] = useState(false)
  const listRef = useRef(null)

  // Read the FAQs from Supabase once, when the page opens.
  useEffect(() => {
    loadFaqs()
      .then((rows) => {
        setFaqs(rows)
        setStatus(
          rows.length > 0
            ? 'Loaded from Supabase'
            : 'Connected to Supabase, but there are no published FAQs.',
        )
      })
      .catch((error) => {
        console.error('Could not load FAQs from Supabase:', error.message)
        setFaqs(sampleFaqs)
        setStatus('Supabase is not connected. Showing built-in sample FAQs.')
      })
  }, [])

  // The big greeting leaves by itself. The holiday look stays until Ritu is pressed again.
  useEffect(() => {
    if (!greeting) return
    const timer = setTimeout(() => setGreeting(false), 5500)
    return () => clearTimeout(timer)
  }, [greeting])

  // Keep the newest message in view.
  useEffect(() => {
    listRef.current.scrollTop = listRef.current.scrollHeight
  }, [messages])

  function toggleHoliday() {
    setHoliday(!holiday)
    setGreeting(!holiday)
  }

  const term = search.trim().toLowerCase()
  const found = faqs.filter((faq) =>
    `${faq.question} ${faq.answer}`.toLowerCase().includes(term),
  )
  const visible = showAll || term ? found : found.slice(0, cardsAtFirst)

  function send(text, answer) {
    const message = text.trim()
    if (!message) return
    setMessages((current) => [
      ...current,
      { from: 'you', text: message },
      { from: 'sahaay', text: answer ?? getReply(message, faqs) },
    ])
  }

  function handleSubmit(event) {
    event.preventDefault()
    send(draft)
    setDraft('')
  }

  return (
    <div className={holiday ? 'page holiday' : 'page'}>
      <header className="topbar">
        <div className="topbar-inner">
          <span className="brand">Sahaay</span>
          <span className="demo-label">Demo data</span>
          <button type="button" className="ritu" aria-pressed={holiday} onClick={toggleHoliday}>
            Ritu
          </button>
        </div>
      </header>

      {holiday && <HolidayEffects />}
      <div role="status">
        {greeting && (
          <div className="greeting">
            <strong>Happy New Year {newYear}!</strong>
            <span>Warm holiday wishes from Ritu</span>
          </div>
        )}
      </div>

      <main>
        <section className="hero">
          <h1>{holiday ? `Happy New Year ${newYear}!` : 'How can we help you today?'}</h1>
          <p>
            Pick a common question or type your own. This is a classroom demo:
            the shop, orders and answers are all fictional.
          </p>
        </section>

        <div className="columns">
          <section aria-labelledby="faq-title">
            <h2 id="faq-title">Common questions</h2>
            <p className="status" role="status">{status}</p>
            <input
              className="search"
              type="search"
              aria-label="Search questions"
              placeholder="Search questions"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
            />
            {term && found.length === 0 && (
              <p className="status">No questions match "{search.trim()}".</p>
            )}
            <div className="faqs">
              {visible.map((faq) => (
                <article className="card" key={faq.id}>
                  <h3>{faq.question}</h3>
                  <p>{faq.answer}</p>
                  <button
                    type="button"
                    aria-label={`Ask in chat: ${faq.question}`}
                    onClick={() => send(faq.question, faq.answer)}
                  >
                    Ask in chat
                  </button>
                </article>
              ))}
            </div>
            {!term && found.length > cardsAtFirst && (
              <button type="button" className="show-more" onClick={() => setShowAll(!showAll)}>
                {showAll ? 'Show fewer' : `Show all ${found.length} questions`}
              </button>
            )}
          </section>

          <section className="chat" aria-labelledby="chat-title">
            <h2 id="chat-title">Chat with Sahaay</h2>
            <div className="messages" ref={listRef} role="log" tabIndex={0} aria-label="Chat messages">
              {messages.map((message, index) => (
                <div className={`message ${message.from}`} key={index}>
                  <strong>{message.from === 'you' ? 'You' : 'Sahaay'}</strong>
                  <p>{message.text}</p>
                </div>
              ))}
            </div>
            <form onSubmit={handleSubmit}>
              <label htmlFor="message">Your message</label>
              <div className="input-row">
                <input
                  id="message"
                  value={draft}
                  onChange={(event) => setDraft(event.target.value)}
                  placeholder="For example: How do returns work?"
                  autoComplete="off"
                  maxLength={300}
                />
                <button type="submit" disabled={!draft.trim()}>
                  Send
                </button>
              </div>
              <small>Replies are pre-written. Please don't enter personal details.</small>
            </form>
          </section>
        </div>
      </main>
    </div>
  )
}

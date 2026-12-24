import { useEffect, useRef, useState } from 'react'
import { sampleFaqs, welcomeMessage } from './demoData.js'
import { getReply } from './getReply.js'
import { loadFaqs } from './supabase.js'

export default function App() {
  const [faqs, setFaqs] = useState([])
  const [status, setStatus] = useState('Loading FAQs...')
  const [messages, setMessages] = useState([
    { from: 'sahaay', text: welcomeMessage },
  ])
  const [draft, setDraft] = useState('')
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

  // Keep the newest message in view.
  useEffect(() => {
    listRef.current.scrollTop = listRef.current.scrollHeight
  }, [messages])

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
    <div className="page">
      <header className="topbar">
        <span className="brand">Sahaay</span>
        <span className="demo-label">Demo data</span>
      </header>

      <main>
        <section className="hero">
          <h1>How can we help you today?</h1>
          <p>
            Pick a common question or type your own. This is a classroom demo:
            the shop, orders and answers are all fictional.
          </p>
        </section>

        <div className="columns">
          <section aria-labelledby="faq-title">
            <h2 id="faq-title">Common questions</h2>
            <p className="status" role="status">{status}</p>
            <div className="faqs">
              {faqs.map((faq) => (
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

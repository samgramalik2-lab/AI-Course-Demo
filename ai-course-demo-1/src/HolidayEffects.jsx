import { useEffect, useRef } from 'react'

const colours = ['#ffd166', '#ff5d73', '#5eead4', '#f8fafc', '#a5b4fc']
const confettiMs = 7000
const pick = (list) => list[Math.floor(Math.random() * list.length)]

function makeConfetti(width, height) {
  // Two bursts, one from each bottom corner.
  return Array.from({ length: 220 }, (_, index) => {
    const fromLeft = index % 2 === 0
    return {
      x: fromLeft ? 0 : width,
      y: height * 0.85,
      vx: (fromLeft ? 1 : -1) * (0.15 + Math.random() * 0.85) * Math.min(width, 1400) * 0.9,
      vy: -(0.6 + Math.random() * 0.8) * height,
      size: 6 + Math.random() * 7,
      angle: Math.random() * Math.PI * 2,
      spin: (Math.random() - 0.5) * 12,
      colour: pick(colours),
    }
  })
}

function makeSnow(width, height) {
  return Array.from({ length: 60 }, () => ({
    x: Math.random() * width,
    y: Math.random() * height,
    size: 1 + Math.random() * 2.5,
    speed: 18 + Math.random() * 40,
    sway: Math.random() * Math.PI * 2,
  }))
}

// Draws confetti once, plus gentle snow for as long as it is on the page.
export default function HolidayEffects() {
  const canvasRef = useRef(null)

  useEffect(() => {
    // Respect visitors who ask their device for less movement.
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return

    const canvas = canvasRef.current
    const context = canvas.getContext('2d')
    let width, height, frame

    function resize() {
      const ratio = Math.min(window.devicePixelRatio || 1, 2)
      width = window.innerWidth
      height = window.innerHeight
      canvas.width = width * ratio
      canvas.height = height * ratio
      context.setTransform(ratio, 0, 0, ratio, 0, 0)
    }
    resize()
    window.addEventListener('resize', resize)

    const confetti = makeConfetti(width, height)
    const snow = makeSnow(width, height)
    const start = performance.now()
    let last = start

    function draw(now) {
      const dt = Math.min((now - last) / 1000, 0.05)
      last = now
      context.clearRect(0, 0, width, height)

      context.fillStyle = 'rgba(255, 255, 255, 0.55)'
      for (const flake of snow) {
        flake.y += flake.speed * dt
        flake.sway += dt
        if (flake.y > height + 5) {
          flake.y = -5
          flake.x = Math.random() * width
        }
        context.beginPath()
        context.arc(flake.x + Math.sin(flake.sway) * 12, flake.y, flake.size, 0, Math.PI * 2)
        context.fill()
      }

      const age = now - start
      if (age < confettiMs) {
        context.globalAlpha = Math.min(1, (confettiMs - age) / 1500)
        for (const piece of confetti) {
          piece.vy += height * 0.75 * dt
          piece.vx *= 1 - 0.9 * dt
          piece.vy = Math.min(piece.vy, height * 0.28)
          piece.x += piece.vx * dt
          piece.y += piece.vy * dt
          piece.angle += piece.spin * dt
          context.save()
          context.translate(piece.x, piece.y)
          context.rotate(piece.angle)
          context.scale(1, Math.cos(piece.angle * 1.7))
          context.fillStyle = piece.colour
          context.fillRect(-piece.size / 2, -piece.size / 3, piece.size, piece.size * 0.66)
          context.restore()
        }
        context.globalAlpha = 1
      }
      frame = requestAnimationFrame(draw)
    }
    frame = requestAnimationFrame(draw)

    return () => {
      cancelAnimationFrame(frame)
      window.removeEventListener('resize', resize)
    }
  }, [])

  return (
    <>
      <div className="lights" aria-hidden="true">
        {Array.from({ length: 24 }, (_, index) => <span key={index} />)}
      </div>
      <canvas className="effects" ref={canvasRef} aria-hidden="true" />
    </>
  )
}

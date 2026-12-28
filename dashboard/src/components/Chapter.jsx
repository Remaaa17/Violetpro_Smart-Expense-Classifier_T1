import { useEffect, useRef, useState } from 'react'

// One part of the story. Its motion starts the first time it is on screen.
function Chapter({ id, tag, title, text, children }) {
  const ref = useRef(null)
  const [seen, setSeen] = useState(false)

  useEffect(() => {
    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) {
        setSeen(true)
        observer.disconnect()
      }
    }, { threshold: 0.15 })
    observer.observe(ref.current)
    return () => observer.disconnect()
  }, [])

  return (
    <section id={id} ref={ref} className={`chapter ${seen ? 'seen' : ''}`}>
      <div className="inner">
        <span className="tag">{tag}</span>
        <h2>{title}</h2>
        {text && <p className="sub">{text}</p>}
        {children}
      </div>
    </section>
  )
}

export default Chapter

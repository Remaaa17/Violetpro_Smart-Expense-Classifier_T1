function Section({ id, number, title, description, children }) {
  return (
    <section className="info-section" id={id}>
      <div className="section-header">
        <span className="section-number">{number}</span>
        <h2>{title}</h2>
        {description && <p className="section-desc">{description}</p>}
      </div>
      {children}
    </section>
  )
}

export default Section

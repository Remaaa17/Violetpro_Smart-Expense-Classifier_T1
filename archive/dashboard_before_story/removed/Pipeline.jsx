const STEPS = [
  ['Text or voice', 'Arabic, English or both'],
  ['Spelling and cleaning', 'Local, no internet needed'],
  ['Language detection', 'Arabic, English or mixed'],
  ['Universal model', 'TF-IDF and Logistic Regression']
]

function Pipeline() {
  return (
    <div className="pipeline">
      <ol className="pipeline-steps">
        {STEPS.map(([title, text]) => (
          <li key={title}><strong>{title}</strong><span>{text}</span></li>
        ))}
      </ol>
      <div className="pipeline-split">
        <div className="pipeline-branch sure">
          <small>70% sure or more</small>
          <strong>Answer in about 2 ms</strong>
          <span>The LLM is not called.</span>
        </div>
        <div className="pipeline-branch unsure">
          <small>Less than 70% sure</small>
          <strong>The LLM decides</strong>
          <span>If it is not available, the Arabic, English or mixed model gives a second opinion.</span>
        </div>
      </div>
    </div>
  )
}

export default Pipeline

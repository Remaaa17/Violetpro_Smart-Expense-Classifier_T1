// How the parts of the project fit together, from the text to the answer.
const INPUTS = [
  ['Dashboard', 'React. Text, or voice in Arabic or English'],
  ['Phone app', 'Flutter. Works offline, asks the API when unsure'],
  ['Other apps', 'REST API, one or several expenses'],
]

const RUNS = [
  ['Docker', 'smart-expense-classifier:latest, API + models + dashboard on port 8000'],
  ['Hugging Face Space', 'Free Gradio + ZeroGPU, a public link'],
  ['Phone', 'The model in Dart, 92% on the 199 new sentences, no internet'],
]

const MEASURED = [
  ['0.51', 'Groq calls per expense'],
  ['13 ms', 'without an LLM'],
  ['1.8 s', 'with an LLM'],
  ['96%', 'right on 100 test sentences'],
]

function Architecture() {
  return (
    <div className="arch">
      <div className="arch-grid">
        <section className="arch-col" aria-label="Where the text comes from">
          <h3>1. Input</h3>
          {INPUTS.map(([name, text]) => <div key={name} className="arch-card"><b>{name}</b><span>{text}</span></div>)}
        </section>

        <section className="arch-col arch-main" aria-label="The pipeline inside the API">
          <h3>2. FastAPI 2.4: the pipeline</h3>
          <ol className="arch-steps">
            <li><b>Spelling</b><span>Local word lists first. Qwen <code>qwen3.8-27b</code> only for unknown or misheard words</span></li>
            <li><b>Clean and split</b><span>Detects Arabic, English or mixed, and finds several expenses in one sentence</span></li>
            <li><b>Universal model</b><span>TF-IDF on words and parts of words + Logistic Regression, 10 categories</span></li>
          </ol>
          <div className="arch-branch">
            <div className="arch-card yes"><b>At least 70% sure</b><span>Answer at once: about 4 of 5 expenses</span></div>
            <div className="arch-card no"><b>Less sure</b><span><code>gpt-oss-120b</code> confirms or corrects it</span></div>
            <div className="arch-card back"><b>Groq not available</b><span>The Arabic, English or mixed model answers</span></div>
            <div className="arch-card unclear"><b>Text not clear</b><span>Asks for details, such as "paid 200"</span></div>
          </div>
          <p className="arch-guard">The Groq key stays on the server. Every call is counted at <code>/api/v1/usage</code>, with at most 90 calls per model a day.</p>
        </section>

        <section className="arch-col" aria-label="Where it runs">
          <h3>3. Where it runs</h3>
          {RUNS.map(([name, text]) => <div key={name} className="arch-card"><b>{name}</b><span>{text}</span></div>)}
        </section>
      </div>

      <div className="arch-measured" aria-label="Measured on the server on 22 December">
        {MEASURED.map(([value, label]) => <div key={label}><b>{value}</b><span>{label}</span></div>)}
        <p>Measured on the Docker server on 22 December, 100 handwritten sentences.</p>
      </div>
    </div>
  )
}

export default Architecture

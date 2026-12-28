import { useState } from 'react'
import logo from '../assets/logo.png'
import { CATEGORY_COLORS, products } from '../data/project'

const PHONE = {
  English: { dir: 'ltr', title: 'Transaction description', button: 'Classify transaction', sure: 'Confidence',
    items: [['Uber ride to the airport', 'Transportation', 99.9], ['Monthly electricity bill', 'Utilities & Services', 99.9]] },
  العربية: { dir: 'rtl', title: 'وصف المعاملة', button: 'صنّف المعاملة', sure: 'الثقة',
    items: [['دفعت فاتورة الكهرباء', 'Utilities & Services', 99.9], ['ركبت ميكروباص للجامعة', 'Transportation', 99.4]] }
}

function Phone() {
  const [language, setLanguage] = useState('English')
  const [item, setItem] = useState(null)
  const [done, setDone] = useState(false)
  const t = PHONE[language]
  return (
    <div>
      <div className="phone">
        <div className="phone-screen" dir={t.dir}>
          <div className="phone-head"><img src={logo} alt="" /><b>Smart Expense Classifier</b></div>
          <div className="phone-body">
            <div className="phone-tabs">
              {Object.keys(PHONE).map((l) => <button key={l} aria-pressed={l === language} onClick={() => { setLanguage(l); setItem(null); setDone(false) }}>{l}</button>)}
            </div>
            <small>{t.title}</small>
            <div className="phone-input">{item ? item[0] : '…'}</div>
            {t.items.map((i) => <button key={i[0]} className="phone-chip" onClick={() => { setItem(i); setDone(false) }}>{i[0]}</button>)}
            <button className="phone-go" disabled={!item} onClick={() => setDone(true)}>{t.button}</button>
            {done && (
              <div className="phone-result swap">
                <span className="pill" style={{ background: CATEGORY_COLORS[item[1]] }}>{item[1]}</span>
                <small>{t.sure}: {item[2]}%</small>
                <div className="track"><div className="fill gold" style={{ '--w': `${item[2]}%` }} /></div>
              </div>
            )}
          </div>
        </div>
      </div>
      <p className="note center">A drawing of the phone app. Choose a sentence, then classify it.</p>
    </div>
  )
}

function Products() {
  return (
    <div className="two products">
      <dl>
        {products.map(([name, tech, text], i) => (
          <div key={name} style={{ '--i': i }}><dt>{name} <span>{tech}</span></dt><dd>{text}</dd></div>
        ))}
      </dl>
      <Phone />
    </div>
  )
}

export default Products

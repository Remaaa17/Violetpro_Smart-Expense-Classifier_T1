// One horizontal bar. `width` is 0 to 100, `value` is the text beside it.
function Bar({ name, width, value, color, gold, index = 0 }) {
  return (
    <div className="bar">
      <span className="bar-name">{name}</span>
      <div className="track">
        <div className={`fill ${gold ? 'gold' : ''}`} style={{ '--w': `${width}%`, '--i': index, background: color }} />
      </div>
      <em>{value}</em>
    </div>
  )
}

export default Bar

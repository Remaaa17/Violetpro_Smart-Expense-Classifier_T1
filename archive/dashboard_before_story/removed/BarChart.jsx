// Horizontal bars for percentages. `series` = [{ key, label, className }]
function BarChart({ rows, series, caption }) {
  return (
    <figure className="chart">
      {series.length > 1 && (
        <div className="chart-legend">
          {series.map((s) => (
            <span key={s.key}><i className={s.className} />{s.label}</span>
          ))}
        </div>
      )}
      <div role="list">
        {rows.map((row) => (
          <div className="chart-row" role="listitem" key={row.name}>
            <div className="chart-name">{row.name}</div>
            <div className="chart-bars">
              {series.map((s) => (
                <div className="chart-line" key={s.key} title={`${row.name}, ${s.label}: ${row[s.key]}%`}>
                  <div className="chart-track">
                    <div className={`chart-fill ${s.className}`} style={{ width: `${row[s.key]}%` }} />
                  </div>
                  <span className="chart-value">{row[s.key]}%</span>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
      {caption && <figcaption>{caption}</figcaption>}
    </figure>
  )
}

export default BarChart

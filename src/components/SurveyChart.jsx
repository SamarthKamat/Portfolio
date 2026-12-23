const TOTAL = 46
const ROWS = [
  { label: 'Saw the campaign on Instagram', count: 36, share: '78.3%' },
  { label: 'Followed through with action', count: 7, share: '15.2%' },
]

/* One dot per survey respondent. */
export default function SurveyChart() {
  return (
    <figure className="flex flex-col gap-6">
      {ROWS.map((row) => (
        <div key={row.label}>
          <div className="flex items-baseline justify-between gap-4 mb-2.5">
            <p className="text-sm font-medium text-[#3F3F50] dark:text-[#D4D4E0]">{row.label}</p>
            <p className="font-display text-2xl font-bold text-[#0B0B12] dark:text-white">{row.share}</p>
          </div>
          <div
            role="img"
            aria-label={`${row.count} of ${TOTAL} respondents, ${row.share}`}
            title={`${row.count} of ${TOTAL} respondents`}
            className="grid gap-1.5"
            style={{ gridTemplateColumns: 'repeat(23, minmax(0, 1fr))' }}
          >
            {Array.from({ length: TOTAL }, (_, i) => (
              <span
                key={i}
                className={`aspect-square rounded-full ${i < row.count ? 'bg-[#2563EB] dark:bg-[#3B82F6]' : 'bg-black/10 dark:bg-white/[0.12]'}`}
              />
            ))}
          </div>
        </div>
      ))}
      <figcaption className="text-xs text-muted">Each dot is one of the 46 people surveyed.</figcaption>
    </figure>
  )
}

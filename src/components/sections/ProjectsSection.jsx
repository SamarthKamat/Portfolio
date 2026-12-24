import { useEffect, useRef, useState } from 'react'
import Reveal from '../Reveal'
import SectionHeading from '../SectionHeading'

function RetailVisual() {
  return (
    <figure className="w-full">
      <p className="text-sm font-medium text-[#3F3F50] dark:text-[#D4D4E0] mb-4">Monthly profit, low point to high point</p>
      <div className="flex flex-col gap-3">
        {[
          { month: 'May', value: '−₹3.7K', left: 0, width: 26.4, color: 'bg-[#DC2626] dark:bg-[#EF4444]', side: 'rounded-l' },
          { month: 'November', value: '+₹10.3K', left: 26.4, width: 73.6, color: 'bg-[#2563EB] dark:bg-[#3B82F6]', side: 'rounded-r' },
        ].map((bar) => (
          <div key={bar.month} title={`${bar.month}: ${bar.value}`}>
            <div className="flex justify-between text-sm mb-1.5">
              <span className="text-muted">{bar.month}</span>
              <span className="font-bold text-[#0B0B12] dark:text-white">{bar.value}</span>
            </div>
            <div className="relative h-5">
              <div className={`absolute inset-y-0 ${bar.color} ${bar.side}`} style={{ left: `${bar.left}%`, width: `${bar.width}%` }} />
              <div className="absolute -inset-y-1 w-px bg-black/40 dark:bg-white/50" style={{ left: '26.4%' }} />
            </div>
          </div>
        ))}
      </div>
      <div className="mt-8" title="Furniture: 62.6% of quantity sold">
        <div className="flex justify-between text-sm mb-1.5">
          <span className="text-muted">Furniture’s share of quantity sold</span>
          <span className="font-bold text-[#0B0B12] dark:text-white">62.6%</span>
        </div>
        <div className="h-5 rounded bg-black/10 dark:bg-white/[0.12]">
          <div className="h-full rounded bg-[#2563EB] dark:bg-[#3B82F6]" style={{ width: '62.6%' }} />
        </div>
      </div>
      <figcaption className="mt-5 text-xs text-muted">Maharashtra was the top profit-generating state.</figcaption>
    </figure>
  )
}

function Flow({ steps }) {
  return (
    <ol className="w-full flex flex-col">
      {steps.map((step, i) => (
        <li key={step.title} className="relative flex gap-4 pb-6 last:pb-0">
          {i < steps.length - 1 && <span className="absolute left-[15px] top-8 bottom-0 w-px bg-[#7C3AED]/40" />}
          <span className="relative w-8 h-8 shrink-0 rounded-full bg-[#7C3AED] text-white text-sm font-bold flex items-center justify-center">{i + 1}</span>
          <div className="flex-1 pt-1">
            <div className="flex items-baseline justify-between gap-3">
              <p className="text-[15px] font-semibold text-[#0B0B12] dark:text-white">{step.title}</p>
              {step.value && <p className="font-display text-xl font-bold text-[#0B0B12] dark:text-white">{step.value}</p>}
            </div>
            <p className="text-sm text-muted leading-relaxed">{step.text}</p>
          </div>
        </li>
      ))}
    </ol>
  )
}

function ActionsVisual() {
  const rows = [
    { tag: 'Losing money', title: 'Raise prices on items sold below cost', value: '₹1,302', note: 'lost in 90 days' },
    { tag: 'Running out', title: 'Reorder 7 items this week', value: '₹33,534', note: 'of weekly sales' },
    { tag: 'Stuck stock', title: 'Clear 4 items that stopped selling', value: '₹32,049', note: 'cash tied up' },
  ]
  return (
    <figure className="w-full">
      <p className="text-sm font-medium text-[#3F3F50] dark:text-[#D4D4E0] mb-2">What the shop owner sees first</p>
      <ul>
        {rows.map((row) => (
          <li key={row.tag} className="flex items-start justify-between gap-4 py-4 border-b border-black/[0.08] dark:border-white/10 last:border-b-0">
            <div>
              <p className="text-sm text-muted">{row.tag}</p>
              <p className="text-[15px] font-semibold text-[#0B0B12] dark:text-white">{row.title}</p>
            </div>
            <div className="text-right shrink-0">
              <p className="font-display text-xl font-bold text-[#0B0B12] dark:text-white">{row.value}</p>
              <p className="text-xs text-muted">{row.note}</p>
            </div>
          </li>
        ))}
      </ul>
      <figcaption className="mt-3 text-xs text-muted">From the built-in sample shop, which uses invented data.</figcaption>
    </figure>
  )
}

const projects = [
  {
    id: 'shop-sales-analyst',
    url: 'https://shop-sales-analyst.onrender.com',
    demo: 'Open live app',
    kind: 'Data product',
    title: 'Shop Sales Analyst',
    result: 'Turns a shop’s sales file into a short list of actions, each with a rupee amount.',
    summary:
      'A web app for small shop owners. They upload an Excel or CSV export and see what loses money, what to reorder and which stock is stuck, then share the report on WhatsApp.',
    stack: ['Python', 'SQL (DuckDB)', 'pandas', 'Streamlit', 'Plotly'],
    visual: <ActionsVisual />,
    study: [
      ['The question', 'Small shops already have sales data in their billing software. How can an owner act on it without an analyst?'],
      ['The data', 'The shop’s own Excel or CSV export. The app handles title rows, total rows, returns and mixed number formats. The demo uses invented data.'],
      ['What I built', 'A cleaning step, seven SQL queries using CTEs and window functions, and plain rules that turn the results into pricing, reorder and clearance actions. Reports export to Excel and WhatsApp.'],
      ['Key decisions', 'The advice uses fixed rules, not AI, so every number can be traced to a query. Customer names are replaced with codes, and uploads are not saved.'],
      ['Limits', 'Reorder quantities use the last 30 days’ average, so they do not allow for festivals or expiry dates. The next step is testing it with real shops.'],
    ],
  },
  {
    id: 'retail-sales',
    url: 'https://app.powerbi.com/view?r=eyJrIjoiMDUwNjdiNGQtMjZiNi00YTE4LTgzZmItOTU5M2M1OWMwZGQyIiwidCI6IjFmNDM2ODQxLWZkMzEtNGFhYy1iNDkyLTlkMWI2OTJjMTU3YiIsImMiOjEwfQ%3D%3D&pageName=f4ea9e8b45a4ae323ccb',
    demo: 'Open live dashboard',
    kind: 'Business intelligence',
    title: 'Retail Sales Analytics Dashboard',
    result: 'Found a ₹14K profit swing between May and November.',
    summary:
      'An interactive Power BI dashboard for multi-state retail sales. Slicers and DAX-driven KPI cards show where profit comes from, by state, category and month.',
    stack: ['Power BI', 'DAX', 'Data modelling'],
    visual: <RetailVisual />,
    study: [
      ['The question', 'Which states, categories and months drive profit, and where is it being lost?'],
      ['The data', 'Multi-state retail sales, by state, product category, units sold, sales and profit across several months.'],
      ['What I built', 'A Power BI dashboard with slicers, dynamic KPI cards and DAX-based visuals that compare states, categories and monthly profit in one place.'],
      ['What I found', 'Maharashtra generated the most profit. Furniture led with 62.6% of quantity sold. Monthly profit moved from −₹3.7K in May to ₹10.3K in November.'],
      ['What I would recommend', 'Plan inventory ahead of the stronger months, test targeted promotions in the weak ones, and check Furniture’s margin as well as its volume before adding stock.'],
    ],
  },
  {
    id: 'ai-briefing',
    url: 'https://worldlensai.netlify.app/',
    demo: 'Open live app',
    kind: 'Generative AI',
    title: 'AI-Powered Global Briefing Platform',
    result: 'Checks each AI-written claim against its cited source.',
    summary:
      'A news briefing app built on the Gemini API. It writes short, topic-wise briefings with citations, then flags unsupported or misleading statements before the reader sees them.',
    stack: ['Gemini API', 'React', 'Prompt engineering'],
    visual: (
      <Flow
        steps={[
          { title: 'Generate', text: 'Gemini writes a short briefing on a topic, with cited sources.' },
          { title: 'Verify', text: 'Every claim is cross-checked against the source it cites.' },
          { title: 'Flag', text: 'Unsupported or misleading statements are marked before display.' },
        ]}
      />
    ),
    study: [
      ['The question', 'AI summaries are quick to read, but they can state things their sources never said. How can a reader know what to trust?'],
      ['The data', 'Topic-wise news content with cited sources, plus the individual claims taken from each generated briefing.'],
      ['What I built', 'A two-stage pipeline. Gemini first writes a structured briefing with citations. Each claim is then checked against the source it cites, in real time.'],
      ['What I learned', 'Linking a source is not the same as verifying a claim. Checking claim by claim catches generalisations that a list of links would hide.'],
      ['What I would do next', 'Show the verification status beside every claim, so readers can jump straight to the original source.'],
    ],
  },
  {
    id: 'multi-disease-detection',
    url: 'https://multi-disease-detection.netlify.app/',
    demo: 'Open live app',
    kind: 'Machine learning',
    title: 'Multi-Disease Detection from Human Speech',
    result: '92.06% accuracy separating healthy from at-risk speech.',
    summary:
      'A two-phase neural network that screens speech recordings, then classifies the likely condition. It combines engineered audio features with deep audio embeddings and runs as a web app.',
    stack: ['Python', 'Keras', 'Librosa', 'Flask', 'React'],
    visual: (
      <Flow
        steps={[
          { title: 'Extract', text: 'Acoustic features are fused with deep audio embeddings.' },
          { title: 'Screen', value: '92.06%', text: 'Phase 1: healthy or at-risk (accuracy).' },
          { title: 'Classify', value: '70.37%', text: 'Phase 2: which condition (multi-class accuracy).' },
        ]}
      />
    ),
    study: [
      ['The question', 'Many health conditions change how people speak. Can a short recording support early, non-invasive screening?'],
      ['The data', 'Labelled speech recordings across several conditions, processed into acoustic features and embeddings from pre-trained audio models.'],
      ['What I built', 'Two stacked LSTM phases: binary screening, then multi-class classification. A weighted loss handles class imbalance, and Flask serves the trained models to a web interface.'],
      ['What I found', 'Binary screening reached 92.06% accuracy and multi-class classification reached 70.37%. Fusing both kinds of audio features worked better than using either alone.'],
      ['Limits', 'This is an academic prototype, not a medical device. It would need clinical validation, and low-confidence predictions should always go to a clinician.'],
    ],
  },
]

function CaseStudy({ project, onClose }) {
  const ref = useRef(null)
  useEffect(() => {
    const dialog = ref.current
    if (!dialog.open) dialog.showModal()
    document.documentElement.style.overflowY = 'hidden'
    return () => {
      document.documentElement.style.overflowY = ''
    }
  }, [])

  return (
    <dialog
      ref={ref}
      onClose={onClose}
      onClick={(e) => e.target === ref.current && ref.current.close()}
      aria-labelledby="case-study-title"
      className="m-auto w-[calc(100%-2rem)] max-w-2xl max-h-[88dvh] rounded-3xl bg-white dark:bg-[#121218] text-[#141414] dark:text-white border border-black/10 dark:border-white/10 backdrop:bg-black/70"
    >
      <div className="p-6 sm:p-9">
        <div className="flex items-start justify-between gap-4 mb-7">
          <div>
            <p className="text-sm text-muted mb-1">{project.kind}</p>
            <h3 id="case-study-title" className="text-2xl font-bold">{project.title}</h3>
          </div>
          <button
            type="button"
            onClick={() => ref.current.close()}
            aria-label="Close case study"
            className="w-10 h-10 shrink-0 rounded-full bg-black/[0.06] dark:bg-white/10 hover:bg-black/10 dark:hover:bg-white/20 cursor-pointer"
          >
            ✕
          </button>
        </div>
        <div className="flex flex-col gap-6">
          {project.study.map(([title, body]) => (
            <div key={title}>
              <h4 className="font-semibold mb-1.5">{title}</h4>
              <p className="text-[15px] text-muted leading-relaxed">{body}</p>
            </div>
          ))}
        </div>
        <a href={project.url} target="_blank" rel="noopener noreferrer" className="btn-primary mt-8">
          {project.demo} ↗
        </a>
      </div>
    </dialog>
  )
}

export default function ProjectsSection() {
  const [open, setOpen] = useState(null)

  return (
    <section id="projects" className="relative py-16 md:py-24 px-5 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto">
        <SectionHeading
          eyebrow="Projects"
          intro="Four projects, all live. Open the demo, or read the case study for the question, the method and what I found."
        >
          Work you can <span className="text-gradient-sunset">open and try.</span>
        </SectionHeading>

        <div className="flex flex-col gap-6">
          {projects.map((project) => (
            <Reveal key={project.id}>
              <article className="card grid lg:grid-cols-[1.15fr_1fr]">
                <div className="p-6 sm:p-9 flex flex-col items-start">
                  <p className="text-sm text-muted mb-2">{project.kind}</p>
                  <h3 className="text-2xl md:text-[1.8rem] font-bold text-[#0B0B12] dark:text-white">{project.title}</h3>
                  <p className="mt-3 text-lg font-semibold text-[#6D28D9] dark:text-[#C4B5FD] leading-snug">{project.result}</p>
                  <p className="mt-3 text-[15px] text-muted leading-relaxed">{project.summary}</p>
                  <ul className="mt-5 flex flex-wrap gap-2" aria-label="Tools used">
                    {project.stack.map((tool) => <li key={tool} className="chip">{tool}</li>)}
                  </ul>
                  <div className="mt-7 flex flex-wrap gap-3">
                    <a href={project.url} target="_blank" rel="noopener noreferrer" className="btn-primary">{project.demo} ↗</a>
                    <button type="button" onClick={() => setOpen(project)} className="btn-secondary">Read case study</button>
                  </div>
                </div>
                <div className="p-6 sm:p-9 flex items-center border-t lg:border-t-0 lg:border-l border-black/[0.07] dark:border-white/[0.08] bg-black/[0.02] dark:bg-white/[0.02]">
                  {project.visual}
                </div>
              </article>
            </Reveal>
          ))}
        </div>
      </div>
      {open && <CaseStudy project={open} onClose={() => setOpen(null)} />}
    </section>
  )
}

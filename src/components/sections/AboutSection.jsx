import Reveal from '../Reveal'
import SectionHeading from '../SectionHeading'

const education = [
  { years: '2026 – 28', degree: 'PGDM, Big Data Analytics', school: 'Goa Institute of Management', result: 'Currently pursuing' },
  { years: '2022 – 26', degree: 'B.E. Computer Engineering', school: 'Goa College of Engineering, Goa University', result: '8.37 CGPA till 7th semester' },
  { years: '2021 – 22', degree: 'HSC, Science', school: 'Purushottam Walawalkar Higher Secondary School', result: '78.67%' },
  { years: '2019 – 20', degree: 'SSC', school: 'Saraswat Vidyalaya High School, Goa Board', result: '91.5%' },
]

const approach = [
  { title: 'Understand the question', text: 'Clarify the decision people need to make, not just the data they have.' },
  { title: 'Explore the data', text: 'Clean it, look for patterns, and check which ones hold up.' },
  { title: 'Model and visualise', text: 'Write the DAX, fit the model, build the dashboard people will use.' },
  { title: 'Recommend', text: 'Turn the numbers into an action, with the evidence and the limits.' },
]

export default function AboutSection() {
  return (
    <section id="about" className="relative py-16 md:py-24 px-5 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto">
        <SectionHeading eyebrow="About">
          An <span className="text-gradient-ocean">engineer who speaks business,</span> and a{' '}
          <span className="text-gradient-sunset">business student who ships code.</span>
        </SectionHeading>

        <div className="grid lg:grid-cols-2 gap-6">
          <Reveal className="card p-6 sm:p-9">
            <h3 className="text-xl font-bold text-[#0B0B12] dark:text-white mb-4">How I work</h3>
            <p className="text-[15px] text-muted leading-relaxed mb-6">
              I can clean the dataset, build the dashboard, write the model or AI pipeline behind it, and present the
              recommendation. One owner, no handoffs.
            </p>
            <ol className="flex flex-col gap-4">
              {approach.map((step, i) => (
                <li key={step.title} className="flex gap-4">
                  <span className="font-display text-xl font-bold text-[#7C3AED] dark:text-[#C4B5FD] w-5 shrink-0">{i + 1}</span>
                  <div>
                    <h4 className="font-semibold text-[#0B0B12] dark:text-white">{step.title}</h4>
                    <p className="text-[15px] text-muted leading-relaxed">{step.text}</p>
                  </div>
                </li>
              ))}
            </ol>
          </Reveal>

          <Reveal delay={0.08} className="card p-6 sm:p-9">
            <h3 className="text-xl font-bold text-[#0B0B12] dark:text-white mb-6">Education</h3>
            <ol className="flex flex-col gap-6">
              {education.map((item) => (
                <li key={item.degree} className="grid sm:grid-cols-[6rem_minmax(0,1fr)] gap-x-5 gap-y-0.5">
                  <p className="text-sm text-muted sm:pt-0.5">{item.years}</p>
                  <div>
                    <h4 className="font-semibold text-[#0B0B12] dark:text-white">{item.degree}</h4>
                    <p className="text-[15px] text-muted">{item.school}</p>
                    <p className="text-[15px] font-medium text-[#6D28D9] dark:text-[#C4B5FD]">{item.result}</p>
                  </div>
                </li>
              ))}
            </ol>
          </Reveal>
        </div>
      </div>
    </section>
  )
}

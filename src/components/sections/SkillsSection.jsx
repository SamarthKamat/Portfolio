import Reveal from '../Reveal'
import SectionHeading from '../SectionHeading'
import nptelEnthusiast from '../../NPTEL Enthusiast.png'
import nptelMotivated from '../../NPTEL MOTIVATED LEARNER.png'
import scholarshipPdf from '../../../Scholarship_Proof.pdf'

const skills = [
  { area: 'Dashboards & BI', tools: ['Power BI', 'DAX', 'Advanced Excel'], used: 'Retail sales dashboard', href: '#projects' },
  { area: 'Data analysis', tools: ['Python', 'pandas', 'NumPy', 'matplotlib'], used: 'Campaign survey analysis at ITG', href: '#journey' },
  { area: 'Machine learning', tools: ['scikit-learn', 'Keras / TensorFlow', 'Librosa'], used: 'Disease detection from speech', href: '#projects' },
  { area: 'Generative AI', tools: ['Gemini API', 'Prompt engineering'], used: 'AI briefing platform', href: '#projects' },
  { area: 'Web apps', tools: ['React', 'Flask', 'JavaScript'], used: 'Text-to-Speech app at ITG', href: '#journey' },
  { area: 'Image processing', tools: ['OpenCV', 'Python'], used: 'Feature extraction at ITG', href: '#journey' },
]

const also = ['SQL', 'R', 'C', 'C++', 'Statistical analysis', 'Regression', 'Forecasting', 'GitHub', 'LaTeX', 'PowerPoint']

const certifications = [
  { name: 'Google AI Essentials', detail: 'Coursera, 5-course specialisation', year: '2026', href: 'https://coursera.org/share/8ee860a09d5f4987c0efd0021b7e552e' },
  { name: 'AI Tools & Claude Workshop', detail: 'Be10X', year: '2026', href: 'https://certx.in/certificate/0270772f-3809-4400-b29b-1e1c61cd09971643660' },
  { name: 'NPTEL Motivated Learner', detail: 'IIT Madras, exams across 4 semesters', year: '2025', href: nptelMotivated },
  { name: 'NPTEL Enthusiast', detail: 'IIT Madras, 8+ exams with a 75%+ pass rate', year: '2024', href: nptelEnthusiast },
  { name: 'Government Scholarship, Classical Music', detail: 'CCRT, ₹48K over two years', year: '2019–21', href: scholarshipPdf },
]

export default function SkillsSection() {
  return (
    <section id="skills" className="relative py-16 md:py-24 px-5 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto">
        <SectionHeading eyebrow="Skills" intro="Each group links to the work where I used it.">
          Skills, <span className="text-gradient-ocean">with proof.</span>
        </SectionHeading>

        <Reveal>
          <ul className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {skills.map((skill) => (
              <li key={skill.area} className="card p-6 flex flex-col">
                <h3 className="text-lg font-bold text-[#0B0B12] dark:text-white">{skill.area}</h3>
                <p className="mt-2 text-[15px] text-muted leading-relaxed">{skill.tools.join(', ')}</p>
                <a href={skill.href} className="mt-auto pt-4 text-sm font-semibold text-[#6D28D9] dark:text-[#C4B5FD] hover:underline">
                  {skill.used} →
                </a>
              </li>
            ))}
          </ul>
          <div className="mt-6 flex flex-wrap items-center gap-2">
            <span className="text-sm text-muted mr-1">Also:</span>
            {also.map((item) => <span key={item} className="chip">{item}</span>)}
          </div>
        </Reveal>

        <Reveal className="mt-14">
          <h3 className="text-2xl font-bold text-[#0B0B12] dark:text-white mb-5">Certifications & scholarship</h3>
          <ul className="card divide-y divide-black/[0.07] dark:divide-white/[0.08]">
            {certifications.map((item) => (
              <li key={item.name}>
                <a
                  href={item.href}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-4 px-6 py-4 hover:bg-[#7C3AED]/[0.07] transition-colors"
                >
                  <div className="flex-1">
                    <p className="font-semibold text-[#0B0B12] dark:text-white">{item.name}</p>
                    <p className="text-sm text-muted">{item.detail}</p>
                  </div>
                  <span className="text-sm text-muted whitespace-nowrap">{item.year}</span>
                  <span className="text-sm font-semibold text-[#6D28D9] dark:text-[#C4B5FD] whitespace-nowrap">View ↗</span>
                </a>
              </li>
            ))}
          </ul>
        </Reveal>
      </div>
    </section>
  )
}

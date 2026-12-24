import React from 'react'
import { motion } from 'framer-motion'
import Reveal from '../Reveal'
import officialPhoto from '../../../Samarth_Photo.jpeg'
import { RESUME_FILENAME, RESUME_PDF } from '../../resume'

const interestPills = [
  'Business Analytics',
  'Data Analytics',
  'Power BI / DAX',
  'Machine Learning',
  'Consulting / Strategy',
]

const proof = [
  { value: 'ITG Goa', label: 'Data analytics & software internship, 2025' },
  { value: '4 live projects', label: 'SQL, Power BI, generative AI and machine learning' },
  { value: '8.37 CGPA', label: 'B.E. Computer Engineering, till 7th semester' },
  { value: '1st place', label: 'TEKFEST 2.0 Escape Room, 2025' },
]

export default function HomeSection() {
  return (
    <>
      <section
        id="home"
        className="relative pt-[112px] pb-14 px-5 sm:px-6 lg:px-8 overflow-hidden"
      >
        <div className="absolute inset-0 bg-grid-dots opacity-40 pointer-events-none" />

        <div className="relative max-w-7xl mx-auto">
          <div className="grid lg:grid-cols-[minmax(0,1fr)_440px] gap-14 lg:gap-16 items-center">

            <div className="relative flex flex-col gap-7 max-w-2xl">
              <Reveal>
                <div className="inline-flex items-center gap-2 section-eyebrow bg-white/70 dark:bg-white/[0.05] border border-black/5 dark:border-white/10 text-[#7C3AED] dark:text-[#C4B5FD]">
                  <span className="relative flex h-2 w-2">
                    <span className="animate-ping absolute inline-flex h-full w-full rounded-full opacity-70 bg-emerald-500"/>
                    <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"/>
                  </span>
                  Summer Internship 2027 · Available
                </div>
              </Reveal>

              <Reveal delay={0.06}>
                <h1 className="font-display text-[2.7rem] sm:text-[3.6rem] md:text-[4.3rem] lg:text-[4.7rem] font-bold leading-[0.98] tracking-[-0.04em] text-[#0B0B12] dark:text-white">
                  Engineering code.
                  <br />
                  <span className="text-gradient-ocean">Analysing data.</span>
                  <br />
                  <span className="text-gradient-sunset">Driving decisions.</span>
                </h1>
              </Reveal>

              <Reveal delay={0.12}>
                <p className="text-[15px] sm:text-base md:text-lg text-[#4A4A55] dark:text-[#9A9AB0] leading-relaxed max-w-xl">
                  <span className="font-semibold text-[#141414] dark:text-white">Samarth Ravindra Kamat</span> — PGDM Big Data Analytics @ Goa Institute of Management, with a Computer Engineering foundation. Bridging <b>Python analytics</b>, <b>Power BI dashboards</b> and <b>AI applications</b> to answer business questions recruiters actually ask.
                </p>
              </Reveal>

              <Reveal delay={0.18}>
                <div className="flex flex-wrap gap-1.5">
                  {interestPills.map((label) => (
                    <span
                      key={label}
                      className="chip"
                    >
                      {label}
                    </span>
                  ))}
                </div>
              </Reveal>

              <Reveal delay={0.24}>
                <div className="flex flex-wrap items-center gap-3 pt-1">
                  <a
                    href="#projects"
                    className="group inline-flex items-center justify-center gap-2 px-6 py-3.5 text-[14px] font-bold rounded-full text-white shadow-[0_8px_30px_rgba(124,58,237,0.35)] hover:shadow-[0_14px_40px_rgba(236,72,153,0.4)] transition-all duration-300 hover:-translate-y-1"
                    style={{ background: 'linear-gradient(135deg, #F59E0B 0%, #EC4899 45%, #7C3AED 100%)' }}
                  >
                    View My Work
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" className="transition-transform group-hover:translate-x-1">
                      <path d="M5 12h14M12 5l7 7-7 7"/>
                    </svg>
                  </a>
                  <a
                    href={RESUME_PDF}
                    download={RESUME_FILENAME}
                    className="group inline-flex items-center justify-center gap-2 px-6 py-3.5 text-[14px] font-bold rounded-full border-2 border-[#141414]/10 dark:border-white/10 text-[#141414] dark:text-white hover:border-[#7C3AED]/50 dark:hover:border-[#A78BFA]/60 hover:text-[#7C3AED] dark:hover:text-[#C4B5FD] transition-all duration-200 backdrop-blur-sm bg-white/60 dark:bg-white/[0.03]"
                  >
                    <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
                      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                      <polyline points="14 2 14 8 20 8"/>
                      <line x1="12" y1="18" x2="12" y2="12"/>
                      <polyline points="9 15 12 12 15 15"/>
                    </svg>
                    Download Resume
                  </a>
                  <a
                    href="https://linkedin.com/in/samarthkamat"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1.5 text-[13px] font-semibold text-[#525252] dark:text-[#9A9AB0] hover:text-[#0A66C2] dark:hover:text-[#60A5FA] transition-colors pl-1"
                  >
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor">
                      <path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>
                    </svg>
                    LinkedIn
                  </a>
                </div>
              </Reveal>
            </div>

            <motion.div
              initial={{ opacity: 0, scale: 0.97 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.9, ease: [0.22, 1, 0.36, 1], delay: 0.1 }}
              className="flex justify-center lg:justify-end relative"
            >
              <div className="relative w-full max-w-[540px] flex flex-col items-center gap-6">
                <div className="relative">
                  <div className="absolute -inset-8 rounded-full opacity-70 blur-2xl pointer-events-none"
                       style={{ background: 'conic-gradient(from 200deg at 50% 50%, #F59E0B, #EC4899, #7C3AED, #06B6D4, #F59E0B)' }} />
                  <div className="relative w-64 h-64 sm:w-[22rem] sm:h-[22rem] lg:w-[26rem] lg:h-[26rem] rounded-full p-3 bg-gradient-to-br from-white/80 to-white/40 dark:from-white/20 dark:to-white/5 shadow-[0_35px_100px_rgba(30,27,75,0.3)] backdrop-blur-xl">
                    <div className="w-full h-full rounded-full overflow-hidden border-[6px] border-white dark:border-white/20 shadow-inner">
                      <img
                        src={officialPhoto}
                        alt="Samarth Ravindra Kamat"
                        width="834"
                        height="893"
                        fetchPriority="high"
                        className="h-full w-full object-cover object-top"
                      />
                    </div>
                  </div>
                </div>
                <div className="flex flex-col items-center gap-2.5">
                  <div className="inline-flex items-center gap-2 px-5 py-2.5 rounded-full bg-white/90 dark:bg-white/[0.12] backdrop-blur-xl border border-black/[0.08] dark:border-white/[0.12] shadow-lg">
                    <span className="mono text-[11.5px] font-extrabold text-gradient-sun leading-none">
                      PGDM - Big Data Analytics · GIM
                    </span>
                  </div>
                </div>
              </div>
            </motion.div>
          </div>

          <Reveal delay={0.2}>
            <dl className="mt-14 grid grid-cols-2 lg:grid-cols-4 gap-px rounded-3xl overflow-hidden border border-black/[0.07] dark:border-white/[0.09] bg-black/[0.07] dark:bg-white/[0.09]">
              {proof.map((item) => (
                <div key={item.value} className="flex flex-col-reverse justify-end p-5 md:p-6 bg-white/90 dark:bg-[#101016]/90">
                  <dt className="mt-1 text-[13px] leading-snug text-muted">{item.label}</dt>
                  <dd className="font-display text-xl md:text-2xl font-bold text-[#0B0B12] dark:text-white">{item.value}</dd>
                </div>
              ))}
            </dl>
          </Reveal>
        </div>
      </section>
    </>
  )
}

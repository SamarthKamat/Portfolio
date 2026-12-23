import Reveal from './Reveal'

export default function SectionHeading({ eyebrow, children, intro }) {
  return (
    <Reveal className="mb-10 md:mb-12 max-w-3xl">
      <p className="mono text-xs font-semibold uppercase tracking-[0.16em] text-[#7C3AED] dark:text-[#C4B5FD] mb-3">{eyebrow}</p>
      <h2 className="font-display text-[2rem] sm:text-[2.6rem] md:text-[3rem] font-bold text-[#0B0B12] dark:text-white">{children}</h2>
      {intro && <p className="mt-4 text-base md:text-lg text-muted leading-relaxed">{intro}</p>}
    </Reveal>
  )
}

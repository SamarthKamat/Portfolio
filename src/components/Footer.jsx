import { EMAIL, LINKEDIN } from '../profile'
import { RESUME_PDF } from '../resume'

export default function Footer() {
  return (
    <footer className="relative border-t border-black/[0.07] dark:border-white/[0.08]">
      {/* Bottom padding keeps the links clear of the floating chat button. */}
      <div className="max-w-7xl mx-auto px-5 sm:px-6 lg:px-8 pt-10 pb-28 flex flex-col md:flex-row md:items-center justify-between gap-5">
        <div>
          <p className="font-display font-bold text-[#0B0B12] dark:text-white">Samarth Ravindra Kamat</p>
          <p className="text-sm text-muted">PGDM Big Data Analytics, Goa Institute of Management, 2026–28</p>
        </div>
        <nav aria-label="Footer" className="flex flex-wrap gap-x-6 gap-y-2 text-[15px] font-semibold text-[#0B0B12] dark:text-white">
          <a href={`mailto:${EMAIL}`} className="hover:underline">Email</a>
          <a href={LINKEDIN} target="_blank" rel="noopener noreferrer" className="hover:underline">LinkedIn</a>
          <a href={RESUME_PDF} target="_blank" rel="noopener noreferrer" className="hover:underline">Resume</a>
        </nav>
      </div>
    </footer>
  )
}

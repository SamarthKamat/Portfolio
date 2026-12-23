import { useState } from 'react'
import Reveal from '../Reveal'
import SectionHeading from '../SectionHeading'
import { EMAIL, LINKEDIN, PHONE_HREF, PHONE_LABEL } from '../../profile'
import { RESUME_FILENAME, RESUME_PDF } from '../../resume'

const roles = ['Business Analytics', 'Data Analytics', 'Product Analytics', 'Business Intelligence', 'Strategy & Consulting']

export default function ContactSection() {
  const [form, setForm] = useState({ name: '', email: '', message: '' })
  const [draft, setDraft] = useState(null)
  const [copied, setCopied] = useState('')

  const update = (key) => (e) => setForm({ ...form, [key]: e.target.value })

  // The site has no server, so the form hands a ready-written email to the visitor's own mail app.
  const handleSubmit = (e) => {
    e.preventDefault()
    const subject = `Portfolio enquiry from ${form.name}`
    const body = `${form.message}\n\n${form.name}\n${form.email}`
    const query = `subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`
    setDraft({
      body,
      gmail: `https://mail.google.com/mail/?view=cm&fs=1&to=${encodeURIComponent(EMAIL)}&su=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`,
    })
    window.location.href = `mailto:${EMAIL}?${query}`
  }

  const copy = async (text, key) => {
    try {
      await navigator.clipboard.writeText(text)
      setCopied(key)
      setTimeout(() => setCopied(''), 2000)
    } catch {
      setCopied('')
    }
  }

  const contacts = [
    { label: 'Email', value: EMAIL, href: `mailto:${EMAIL}` },
    { label: 'LinkedIn', value: 'linkedin.com/in/samarthkamat', href: LINKEDIN, external: true },
    { label: 'Phone', value: PHONE_LABEL, href: PHONE_HREF },
  ]

  return (
    <section id="contact" className="relative py-16 md:py-24 px-5 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto">
        <SectionHeading eyebrow="Contact" intro="I am open to Summer 2027 internships and full-time analytics roles.">
          Have a problem worth <span className="text-gradient-sunset">solving with data?</span>
        </SectionHeading>

        <div className="grid lg:grid-cols-2 gap-6 items-start">
          <Reveal className="card p-6 sm:p-9">
            <ul className="flex flex-col gap-5">
              {contacts.map((item) => (
                <li key={item.label} className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <p className="text-sm text-muted">{item.label}</p>
                    <a
                      href={item.href}
                      {...(item.external ? { target: '_blank', rel: 'noopener noreferrer' } : {})}
                      className="text-[17px] font-semibold text-[#0B0B12] dark:text-white hover:underline"
                    >
                      {item.value}
                    </a>
                  </div>
                  {item.label === 'Email' && (
                    <button type="button" onClick={() => copy(EMAIL, 'email')} className="chip cursor-pointer hover:border-[#7C3AED]">
                      {copied === 'email' ? 'Copied' : 'Copy email'}
                    </button>
                  )}
                </li>
              ))}
            </ul>

            <div className="mt-8 pt-7 border-t border-black/[0.07] dark:border-white/[0.08]">
              <h3 className="font-semibold text-[#0B0B12] dark:text-white mb-3">Roles I am looking for</h3>
              <ul className="flex flex-wrap gap-2">
                {roles.map((role) => <li key={role} className="chip">{role}</li>)}
              </ul>
            </div>

            <div className="mt-8 flex flex-wrap gap-3">
              <a href={RESUME_PDF} download={RESUME_FILENAME} className="btn-primary">Download resume</a>
              <a href={RESUME_PDF} target="_blank" rel="noopener noreferrer" className="btn-secondary">View resume ↗</a>
            </div>
          </Reveal>

          <Reveal delay={0.08} className="card p-6 sm:p-9">
            <form onSubmit={handleSubmit} className="flex flex-col gap-5">
              <div>
                <label htmlFor="contact-name" className="field-label">Your name</label>
                <input id="contact-name" autoComplete="name" required value={form.name} onChange={update('name')} className="field" />
              </div>
              <div>
                <label htmlFor="contact-email" className="field-label">Your email</label>
                <input id="contact-email" type="email" autoComplete="email" required value={form.email} onChange={update('email')} className="field" />
              </div>
              <div>
                <label htmlFor="contact-message" className="field-label">Message</label>
                <textarea
                  id="contact-message"
                  required
                  rows={5}
                  value={form.message}
                  onChange={update('message')}
                  placeholder="Tell me about the role or the problem you are hiring for."
                  className="field resize-y"
                />
              </div>
              <button type="submit" className="btn-primary w-full justify-center">Write email</button>
              <p className="text-sm text-muted">This opens your email app with the message filled in, ready to send.</p>
              <div role="status">
                {draft && (
                  <div className="rounded-2xl p-4 bg-[#7C3AED]/10">
                    <p className="text-[15px] font-semibold text-[#0B0B12] dark:text-white mb-3">Email app didn’t open?</p>
                    <div className="flex flex-wrap gap-2">
                      <a href={draft.gmail} target="_blank" rel="noopener noreferrer" className="chip hover:border-[#7C3AED]">Open in Gmail ↗</a>
                      <button type="button" onClick={() => copy(draft.body, 'message')} className="chip cursor-pointer hover:border-[#7C3AED]">
                        {copied === 'message' ? 'Copied' : 'Copy message'}
                      </button>
                    </div>
                  </div>
                )}
              </div>
            </form>
          </Reveal>
        </div>
      </div>
    </section>
  )
}

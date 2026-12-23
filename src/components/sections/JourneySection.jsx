import Reveal from '../Reveal'
import SectionHeading from '../SectionHeading'
import SurveyChart from '../SurveyChart'

const deliverables = [
  {
    title: 'Survey analysis',
    text: 'Explored a 46-person survey on social media campaign exposure and audience trust in Python, with 9 detailed visualisations.',
  },
  {
    title: 'Text-to-Speech web app',
    text: 'Designed and built a full-stack React and Flask app with multilingual support, voice selection, live playback and audio downloads.',
  },
  {
    title: 'Image processing',
    text: 'Implemented bit-plane slicing, Fourier Transform, sharpening and Canny edge detection in OpenCV for object recognition and compression.',
  },
]

const highlights = [
  {
    year: '2025',
    title: 'Head Coordinator, Student Badminton Committee',
    text: "Ran the badminton event at HAPPENINGS, Goa College of Engineering's inter-collegiate fest: fixtures, team logistics, scheduling and on-ground operations.",
  },
  {
    year: '2025',
    title: '1st place, TEKFEST 2.0 Escape Room',
    text: "Won a timed analytical problem-solving event organised by DBCE's MESH and DBEATS Councils.",
  },
  {
    year: '2023 – present',
    title: 'Team Auction Coordinator, Badminton',
    text: 'Evaluate players and support auction strategy, team composition and final roster decisions across annual leagues.',
  },
  {
    year: '2023 – 24',
    title: 'Goa University badminton champion',
    text: "Key player in the college men's team that won the Inter-Collegiate Championship. Also 3rd in men's doubles at Shuttle Fiesta 2024.",
  },
  {
    year: '2019 – 21',
    title: 'Represented Goa in harmonium',
    text: 'Played at the national-level Kala Utsav, and won 1st place at the Goa State-Level Harmonium Competition in 2019.',
  },
]

export default function JourneySection() {
  return (
    <section id="journey" className="relative py-16 md:py-24 px-5 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto">
        <SectionHeading eyebrow="Experience">
          Where I have <span className="text-gradient-ocean">put it to work.</span>
        </SectionHeading>

        <Reveal>
          <article className="card grid lg:grid-cols-[1.15fr_1fr]">
            <div className="p-6 sm:p-9">
              <p className="text-sm text-muted mb-2">Internship, July – September 2025</p>
              <h3 className="text-2xl md:text-[1.8rem] font-bold text-[#0B0B12] dark:text-white">Industrial Trainee</h3>
              <p className="mt-1 text-lg font-semibold text-[#6D28D9] dark:text-[#C4B5FD]">Info Tech Corporation of Goa Ltd. (ITG)</p>
              <ul className="mt-6 flex flex-col gap-5">
                {deliverables.map((item) => (
                  <li key={item.title}>
                    <h4 className="font-semibold text-[#0B0B12] dark:text-white">{item.title}</h4>
                    <p className="mt-1 text-[15px] text-muted leading-relaxed">{item.text}</p>
                  </li>
                ))}
              </ul>
            </div>
            <div className="p-6 sm:p-9 border-t lg:border-t-0 lg:border-l border-black/[0.07] dark:border-white/[0.08] bg-black/[0.02] dark:bg-white/[0.02]">
              <h4 className="text-xl font-bold text-[#0B0B12] dark:text-white mb-6">Most people saw the campaign. Few acted on it.</h4>
              <SurveyChart />
            </div>
          </article>
        </Reveal>

        <Reveal className="mt-14">
          <h3 className="text-2xl font-bold text-[#0B0B12] dark:text-white mb-5">Leadership & achievements</h3>
          <ul className="card divide-y divide-black/[0.07] dark:divide-white/[0.08]">
            {highlights.map((item) => (
              <li key={item.title} className="px-6 py-5 grid sm:grid-cols-[8.5rem_minmax(0,1fr)] gap-1 sm:gap-6">
                <p className="text-sm text-muted sm:pt-0.5">{item.year}</p>
                <div>
                  <h4 className="font-semibold text-[#0B0B12] dark:text-white">{item.title}</h4>
                  <p className="mt-1 text-[15px] text-muted leading-relaxed">{item.text}</p>
                </div>
              </li>
            ))}
          </ul>
        </Reveal>
      </div>
    </section>
  )
}

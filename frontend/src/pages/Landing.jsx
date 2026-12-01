import { Link } from "react-router-dom";
import { ArrowRight, Brain, FileSearch, Handshake, MapPin, ShieldCheck, Target } from "lucide-react";
import { FACTOR_LABELS, FACTOR_WEIGHTS } from "../components/MatchWidgets";

const FEATURES = [
  { icon: Brain, title: "AI opportunity discovery", text: "TF-IDF language analysis and cosine similarity compare what you need with what others offer, and the reverse." },
  { icon: Target, title: "Explainable scores", text: "Every match shows five factor scores, their weights and plain-language reasons. No black box." },
  { icon: Handshake, title: "Complementary logic", text: "A packaging firm and a food brand are partners; two packaging firms are competitors. The engine knows the difference." },
  { icon: MapPin, title: "Gaps and next actions", text: "See what could block a deal, such as distance or unmet requirements, and get concrete next steps." },
  { icon: FileSearch, title: "Search and filter", text: "Browse the full directory by industry, city and size, then save promising businesses." },
  { icon: ShieldCheck, title: "Role-based and secure", text: "JWT authentication, bcrypt password hashing and separate business and admin spaces." },
];

export default function Landing() {
  return (
    <>
      <section className="bg-gradient-to-br from-navy-950 via-navy-900 to-navy-700 text-white">
        <div className="mx-auto grid max-w-7xl items-center gap-10 px-4 py-16 sm:px-6 lg:grid-cols-2 lg:py-24">
          <div>
            <span className="badge bg-teal-500/20 text-teal-300">B2B opportunity intelligence</span>
            <h1 className="mt-4 text-4xl font-extrabold leading-tight text-white sm:text-5xl">
              Find the right business partners, <span className="text-teal-400">with reasons you can trust.</span>
            </h1>
            <p className="mt-5 max-w-xl text-lg text-navy-200">
              BizScout AI ranks potential suppliers, customers and collaborators for your business, scores each one on five
              transparent factors, and tells you what to do next.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Link to="/register" className="btn-primary px-6 py-3 text-base">Register your business <ArrowRight className="h-4 w-4" /></Link>
              <Link to="/login" className="btn border border-navy-400 px-6 py-3 text-base text-white hover:bg-navy-800">Log in</Link>
            </div>
          </div>
          <div className="rounded-2xl border border-navy-600 bg-navy-800/60 p-6 backdrop-blur">
            <h2 className="mb-1 text-lg font-bold text-white">How a match is scored</h2>
            <p className="mb-5 text-sm text-navy-300">Weighted, explainable, and identical for every business.</p>
            <div className="space-y-4">
              {Object.keys(FACTOR_LABELS).map((k) => (
                <div key={k}>
                  <div className="mb-1 flex justify-between text-sm"><span className="text-navy-100">{FACTOR_LABELS[k]}</span><span className="font-semibold text-teal-300">{FACTOR_WEIGHTS[k]}%</span></div>
                  <div className="h-2.5 rounded-full bg-navy-700"><div className="h-full rounded-full bg-teal-400" style={{ width: `${FACTOR_WEIGHTS[k] * 2.6}%` }} /></div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6">
        <h2 className="text-center text-3xl font-bold text-navy-900">Built for realistic partnerships</h2>
        <p className="mx-auto mt-2 max-w-2xl text-center text-slate-500">Everything you need to go from "who should I talk to?" to a first conversation.</p>
        <div className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map(({ icon: Icon, title, text }) => (
            <div key={title} className="card">
              <span className="mb-3 flex h-11 w-11 items-center justify-center rounded-lg bg-teal-50 text-teal-600"><Icon className="h-6 w-6" /></span>
              <h3 className="font-bold text-navy-900">{title}</h3>
              <p className="mt-1 text-sm text-slate-600">{text}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="bg-white py-16">
        <div className="mx-auto max-w-4xl px-4 text-center sm:px-6">
          <h2 className="text-3xl font-bold text-navy-900">How it works</h2>
          <div className="mt-8 grid gap-6 text-left sm:grid-cols-3">
            {[["1", "Describe your business", "Tell us what you offer, what you need and any partnership requirements."],
              ["2", "Get ranked matches", "The AI scores every business in the directory against your profile."],
              ["3", "Connect", "Read the explanation, save favourites and send an inquiry."]].map(([n, t, d]) => (
              <div key={n}><span className="flex h-9 w-9 items-center justify-center rounded-full bg-navy-800 font-bold text-white">{n}</span><h3 className="mt-3 font-bold text-navy-900">{t}</h3><p className="mt-1 text-sm text-slate-600">{d}</p></div>
            ))}
          </div>
          <Link to="/register" className="btn-primary mt-10 px-6 py-3 text-base">Start discovering opportunities</Link>
        </div>
      </section>
    </>
  );
}

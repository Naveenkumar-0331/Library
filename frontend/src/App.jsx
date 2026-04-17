import { NavLink, Route, Routes } from "react-router-dom";

import BookDetailPage from "./pages/BookDetailPage";
import DashboardPage from "./pages/DashboardPage";
import QuestionPage from "./pages/QuestionPage";

const navItemClass = ({ isActive }) =>
  `rounded-full px-5 py-2.5 text-sm font-medium transition-all duration-300 ${
    isActive
      ? "bg-primary/20 text-primaryGlow shadow-[0_0_20px_rgba(59,130,246,0.2)] border border-primary/30"
      : "text-textMuted hover:bg-white/5 hover:text-textMain border border-transparent"
  }`;

function App() {
  return (
    <div className="relative min-h-screen bg-background text-textMain overflow-hidden selection:bg-primary/30 selection:text-primaryGlow">
      {/* Dynamic Background Elements */}
      <div className="pointer-events-none absolute -top-[20%] -left-[10%] h-[70vh] w-[70vw] rounded-full bg-primary/10 blur-[120px]" />
      <div className="pointer-events-none absolute top-[40%] -right-[20%] h-[60vh] w-[60vw] rounded-full bg-secondary/10 blur-[120px]" />
      <div className="pointer-events-none absolute -bottom-[10%] left-[20%] h-[50vh] w-[50vw] rounded-full bg-accent/5 blur-[100px]" />

      <div className="relative z-10 mx-auto flex min-h-screen w-full max-w-7xl flex-col px-4 py-6 sm:px-6 lg:px-8">
        <header className="mb-10 flex flex-col gap-5 glass-panel p-6 md:flex-row md:items-center md:justify-between animate-float">
          <div>
            <div className="flex items-center gap-3">
              <span className="flex h-2 w-2 rounded-full bg-primaryGlow animate-pulse"></span>
              <p className="font-display text-xs uppercase tracking-[0.35em] text-primaryGlow">
                Document Intelligence
              </p>
            </div>
            <h1 className="mt-2 text-4xl font-bold tracking-tight sm:text-5xl bg-gradient-to-br from-white via-white to-white/40 bg-clip-text text-transparent">
              ShelfSense
            </h1>
            <p className="mt-3 max-w-2xl text-sm leading-relaxed text-textMuted sm:text-base">
              Full-stack book intelligence with AI insights and contextual citation-backed retrieval.
            </p>
          </div>
          <nav className="flex flex-wrap items-center gap-2 rounded-[2rem] bg-surface/30 p-2 border border-glassBorder backdrop-blur-md">
            <NavLink to="/" className={navItemClass} end>
              Dashboard
            </NavLink>
            <NavLink to="/ask" className={navItemClass}>
              Q&A
            </NavLink>
          </nav>
        </header>

        <main className="flex-1">
          <Routes>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/books/:bookId" element={<BookDetailPage />} />
            <Route path="/ask" element={<QuestionPage />} />
          </Routes>
        </main>
      </div>
    </div>
  );
}

export default App;

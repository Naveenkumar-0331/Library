import { useEffect, useMemo, useState } from "react";

import { api } from "../api/client";
import BookCard from "../components/BookCard";

const initialForm = {
  title: "",
  author: "",
  rating: "",
  review_count: "",
  book_url: "",
  description: "",
};

function DashboardPage() {
  const [books, setBooks] = useState([]);
  const [query, setQuery] = useState("");
  const [form, setForm] = useState(initialForm);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [scraping, setScraping] = useState(false);
  const [error, setError] = useState("");

  const loadBooks = async (search = "") => {
    setLoading(true);
    setError("");
    try {
      const data = await api.listBooks(search);
      setBooks(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadBooks();
  }, []);

  const stats = useMemo(() => {
    const processed = books.filter((book) => book.processed_at).length;
    const withRatings = books.filter((book) => book.rating).length;
    return [
      { label: "Books in library", value: books.length },
      { label: "AI-enriched records", value: processed },
      { label: "Books with ratings", value: withRatings },
    ];
  }, [books]);

  const handleSearch = async (event) => {
    event.preventDefault();
    loadBooks(query);
  };

  const handleChange = (event) => {
    const { name, value } = event.target;
    setForm((current) => ({ ...current, [name]: value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setSubmitting(true);
    setError("");
    try {
      await api.uploadBooks({
        ...form,
        rating: form.rating ? Number(form.rating) : undefined,
        review_count: form.review_count ? Number(form.review_count) : undefined,
      });
      setForm(initialForm);
      await loadBooks(query);
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleScrape = async () => {
    setScraping(true);
    setError("");
    try {
      await api.scrapeBooks({ pages: 2, limit: 6, headless: true });
      await loadBooks(query);
    } catch (err) {
      setError(err.message);
    } finally {
      setScraping(false);
    }
  };

  return (
    <section className="grid gap-8 lg:grid-cols-[1.5fr_0.9fr]">
      <div className="space-y-8">
        <section className="overflow-hidden glass-panel relative p-8">
          <div className="absolute inset-0 bg-gradient-to-br from-primary/10 via-secondary/5 to-transparent pointer-events-none" />
          <div className="relative z-10 grid gap-8 lg:grid-cols-[1.2fr_0.8fr]">
            <div>
              <p className="font-display text-xs uppercase tracking-[0.35em] text-primaryGlow">
                AI + RAG Assignment
              </p>
              <h2 className="mt-3 max-w-2xl text-3xl font-bold sm:text-5xl text-textMain tracking-tight">
                Turn scattered book metadata into searchable intelligence.
              </h2>
              <p className="mt-4 max-w-2xl text-sm leading-relaxed text-textMuted sm:text-base">
                Ingest books, run LM Studio-powered insights, and answer questions with
                chunk-level retrieval and source citations.
              </p>
              <div className="mt-8 flex flex-wrap gap-4">
                <button
                  onClick={handleScrape}
                  className="neon-btn"
                  disabled={scraping}
                >
                  {scraping ? "Scraping books..." : "Run Selenium scraper"}
                </button>
                <a
                  href="/ask"
                  className="rounded-full border border-glassBorder px-6 py-3 font-semibold text-textMain transition-all hover:bg-white/5 active:scale-95"
                >
                  Jump to Q&A
                </a>
              </div>
            </div>

            <div className="grid gap-4">
              {stats.map((stat) => (
                <div
                  key={stat.label}
                  className="rounded-3xl border border-glassBorder bg-surface/40 p-5 backdrop-blur-md transition-all hover:border-primary/30 hover:bg-surface/60"
                >
                  <div className="text-sm text-textMuted">{stat.label}</div>
                  <div className="mt-2 font-display text-4xl font-bold text-textMain">{stat.value}</div>
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className="glass-panel p-6">
          <form className="flex flex-col gap-4 md:flex-row" onSubmit={handleSearch}>
            <input
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Search by title or author"
              className="flex-1 rounded-full border border-glassBorder bg-surface/50 px-6 py-4 text-sm text-textMain placeholder-textMuted outline-none ring-0 transition hover:bg-surface focus:border-primary/50 focus:bg-surface"
            />
            <button
              type="submit"
              className="rounded-full bg-surfaceHover px-8 py-4 font-semibold text-textMain transition hover:bg-primary/20 hover:text-primaryGlow active:scale-95 border border-glassBorder hover:border-primary/50"
            >
              Search library
            </button>
          </form>
          {error ? <p className="mt-4 text-sm text-red-400">{error}</p> : null}
        </section>

        <section className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">
          {loading ? (
            <div className="col-span-full rounded-3xl border border-dashed border-glassBorder bg-surface/20 p-12 text-center text-sm text-textMuted">
              <span className="flex h-5 w-5 mx-auto mb-3 rounded-full bg-primary animate-ping"></span>
              Loading books...
            </div>
          ) : books.length ? (
            books.map((book) => <BookCard key={book.id} book={book} />)
          ) : (
            <div className="col-span-full rounded-3xl border border-dashed border-glassBorder bg-surface/20 p-12 text-center text-sm text-textMuted">
              No books found yet. Use the scraper or add a book manually.
            </div>
          )}
        </section>
      </div>

      <aside className="glass-panel h-max p-8 border-t border-t-glassBorder/80">
        <p className="font-display text-xs uppercase tracking-[0.35em] text-accent">
          Manual Ingest
        </p>
        <h3 className="mt-3 text-2xl font-semibold text-textMain">
          Add a book to the pipeline
        </h3>
        <p className="mt-2 text-sm leading-relaxed text-textMuted">
          Submit raw metadata and the backend will generate summary, genre,
          recommendations, sentiment, chunks, and embeddings automatically.
        </p>

        <form className="mt-8 space-y-5" onSubmit={handleSubmit}>
          <input
            name="title"
            value={form.title}
            onChange={handleChange}
            placeholder="Book title"
            className="w-full rounded-2xl border border-glassBorder bg-surface/40 px-5 py-4 text-sm text-textMain placeholder-textMuted outline-none focus:border-accent/50 focus:bg-surface"
            required
          />
          <input
            name="author"
            value={form.author}
            onChange={handleChange}
            placeholder="Author"
            className="w-full rounded-2xl border border-glassBorder bg-surface/40 px-5 py-4 text-sm text-textMain placeholder-textMuted outline-none focus:border-accent/50 focus:bg-surface"
          />
          <input
            name="book_url"
            value={form.book_url}
            onChange={handleChange}
            placeholder="Source URL"
            className="w-full rounded-2xl border border-glassBorder bg-surface/40 px-5 py-4 text-sm text-textMain placeholder-textMuted outline-none focus:border-accent/50 focus:bg-surface"
            required
          />
          <div className="grid gap-5 sm:grid-cols-2">
            <input
              name="rating"
              value={form.rating}
              onChange={handleChange}
              placeholder="Rating"
              className="w-full rounded-2xl border border-glassBorder bg-surface/40 px-5 py-4 text-sm text-textMain placeholder-textMuted outline-none focus:border-accent/50 focus:bg-surface"
            />
            <input
              name="review_count"
              value={form.review_count}
              onChange={handleChange}
              placeholder="Review count"
              className="w-full rounded-2xl border border-glassBorder bg-surface/40 px-5 py-4 text-sm text-textMain placeholder-textMuted outline-none focus:border-accent/50 focus:bg-surface"
            />
          </div>
          <textarea
            name="description"
            value={form.description}
            onChange={handleChange}
            rows={7}
            placeholder="Paste a description or review text"
            className="w-full rounded-2xl border border-glassBorder bg-surface/40 px-5 py-4 text-sm text-textMain placeholder-textMuted outline-none focus:border-accent/50 focus:bg-surface resize-none"
            required
          />
          <button
            type="submit"
            className="w-full rounded-full bg-accent/20 border border-accent/30 hover:bg-accent/30 hover:border-accent/50 px-6 py-4 font-semibold text-accent transition-all active:scale-95 disabled:opacity-50"
            disabled={submitting}
          >
            {submitting ? "Processing book..." : "Upload and process"}
          </button>
        </form>
      </aside>
    </section>
  );
}

export default DashboardPage;

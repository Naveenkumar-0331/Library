import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { api } from "../api/client";

function BookDetailPage() {
  const { bookId } = useParams();
  const [book, setBook] = useState(null);
  const [related, setRelated] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    const load = async () => {
      try {
        const [bookData, relatedData] = await Promise.all([
          api.getBook(bookId),
          api.getRelatedBooks(bookId),
        ]);
        setBook(bookData);
        setRelated(relatedData);
      } catch (err) {
        setError(err.message);
      }
    };
    load();
  }, [bookId]);

  if (error) {
    return <div className="rounded-[24px] bg-white/80 p-6 text-red-600">{error}</div>;
  }

  if (!book) {
    return <div className="rounded-[24px] bg-white/80 p-6 text-ink/60">Loading book...</div>;
  }

  const insightCards = [
    { label: "Summary", value: book.summary || "Not generated yet." },
    { label: "Genre", value: book.genre || "Unknown" },
    { label: "Sentiment", value: book.sentiment || "Unknown" },
    {
      label: "Recommendation logic",
      value: book.recommendation_blurb || "Recommendation insight not generated yet.",
    },
  ];

  return (
    <section className="space-y-8 min-h-screen">
      <Link to="/" className="inline-flex items-center gap-2 text-sm font-semibold text-textMuted hover:text-white transition-colors">
        ← Back to dashboard
      </Link>

      <div className="grid gap-8 lg:grid-cols-[1.35fr_0.75fr]">
        <article className="glass-panel p-8 md:p-10 relative overflow-hidden">
          <div className="absolute top-0 right-0 w-64 h-64 bg-primary/10 rounded-full blur-[80px] pointer-events-none" />
          <p className="font-display text-xs uppercase tracking-[0.35em] text-primaryGlow relative z-10">
            Book detail
          </p>
          <h2 className="mt-4 font-display text-4xl leading-tight font-bold text-textMain relative z-10">{book.title}</h2>
          <p className="mt-2 text-lg text-textMuted font-medium relative z-10">{book.author}</p>

          <div className="mt-8 grid gap-4 sm:grid-cols-3 relative z-10">
            <div className="rounded-3xl bg-surface/40 border border-glassBorder p-5 backdrop-blur-md">
              <div className="text-xs uppercase tracking-[0.2em] text-textMuted">Rating</div>
              <div className="mt-2 font-display text-3xl font-bold text-primaryGlow">{book.rating || "n/a"}</div>
            </div>
            <div className="rounded-3xl bg-surface/40 border border-glassBorder p-5 backdrop-blur-md">
              <div className="text-xs uppercase tracking-[0.2em] text-textMuted">Reviews</div>
              <div className="mt-2 font-display text-3xl font-bold text-secondary">{book.review_count || "n/a"}</div>
            </div>
            <div className="rounded-3xl bg-surface/40 border border-glassBorder p-5 backdrop-blur-md">
              <div className="text-xs uppercase tracking-[0.2em] text-textMuted">Source</div>
              <div className="mt-2 text-base font-semibold text-accent break-words">{book.source_site}</div>
            </div>
          </div>

          <div className="mt-10 rounded-3xl border border-glassBorder bg-surface/30 p-6 md:p-8 relative z-10">
            <h3 className="font-display text-2xl font-bold text-textMain">Description</h3>
            <p className="mt-4 whitespace-pre-line text-base leading-relaxed text-textMuted/90">
              {book.description || "No description available."}
            </p>
          </div>

          <div className="mt-8 grid gap-4 md:grid-cols-2 relative z-10">
            {insightCards.map((item) => (
              <div key={item.label} className="rounded-3xl border border-glassBorder bg-surface/30 p-6 hover:bg-surface/50 transition-colors">
                <div className="font-display text-xs uppercase tracking-[0.25em] text-secondary">
                  {item.label}
                </div>
                <p className="mt-3 text-sm leading-relaxed text-textMain/90">{item.value}</p>
              </div>
            ))}
          </div>
        </article>

        <aside className="space-y-8">
          <div className="glass-panel p-8">
            <h3 className="font-display text-2xl font-bold text-textMain">Related books</h3>
            <div className="mt-6 space-y-4">
              {related.length ? (
                related.map((item) => (
                  <Link
                    key={item.id}
                    to={`/books/${item.id}`}
                    className="block rounded-3xl border border-glassBorder bg-surface/30 p-5 transition-all hover:bg-surface/60 hover:border-primary/50 hover:-translate-y-1"
                  >
                    <div className="font-display text-xl font-bold text-textMain">{item.title}</div>
                    <div className="mt-1 text-sm text-textMuted font-medium">{item.author}</div>
                    <div className="mt-4 flex items-center justify-between">
                      <div className="text-xs font-semibold uppercase tracking-[0.2em] text-accent">
                         Similarity
                      </div>
                      <div className="text-sm font-bold text-accent px-2 py-1 bg-accent/10 rounded-lg">{item.similarity}</div>
                    </div>
                  </Link>
                ))
              ) : (
                <p className="text-sm leading-relaxed text-textMuted">
                  Add a few more books to unlock recommendation results.
                </p>
              )}
            </div>
          </div>

          <div className="rounded-[32px] border border-glassBorder bg-[linear-gradient(135deg,_rgba(31,41,55,0.97),_rgba(59,130,246,0.1))] p-8 shadow-glow">
            <h3 className="font-display text-2xl font-bold text-textMain">Chunk preview</h3>
            <p className="mt-3 text-sm leading-relaxed text-textMuted">
              The RAG engine indexes overlapping chunks for retrieval and citation.
            </p>
            <div className="mt-6 space-y-4">
              {(book.chunks || []).slice(0, 3).map((chunk) => (
                <div key={chunk.id} className="rounded-2xl bg-surface/60 border border-glassBorder p-5 text-sm leading-relaxed text-textMain/80 backdrop-blur-md">
                  <div className="mb-3 font-display text-xs font-semibold uppercase tracking-[0.25em] text-primaryGlow">
                    Chunk {chunk.chunk_index}
                  </div>
                  {chunk.content}
                </div>
              ))}
            </div>
          </div>
        </aside>
      </div>
    </section>
  );
}

export default BookDetailPage;

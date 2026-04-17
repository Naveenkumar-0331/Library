import { useEffect, useState } from "react";

import { api } from "../api/client";

function QuestionPage() {
  const [books, setBooks] = useState([]);
  const [question, setQuestion] = useState("");
  const [bookId, setBookId] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .listBooks()
      .then(setBooks)
      .catch((err) => setError(err.message));
  }, []);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      const payload = {
        question,
        top_k: 4,
      };
      if (bookId) {
        payload.book_id = Number(bookId);
      }
      const data = await api.askQuestion(payload);
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="grid gap-8 lg:grid-cols-[0.95fr_1.05fr]">
      <div className="glass-panel p-8">
        <p className="font-display text-xs uppercase tracking-[0.35em] text-accent">
          Retrieval Q&A
        </p>
        <h2 className="mt-3 font-display text-3xl font-bold text-textMain">
          Ask grounded questions about your books
        </h2>
        <p className="mt-3 text-sm leading-relaxed text-textMuted">
          Questions are embedded, matched against stored book chunks, then answered with
          LM Studio using the retrieved context.
        </p>

        <form className="mt-8 space-y-5" onSubmit={handleSubmit}>
          <select
            value={bookId}
            onChange={(event) => setBookId(event.target.value)}
            className="w-full rounded-2xl border border-glassBorder bg-surface/40 px-5 py-4 text-sm text-textMain outline-none focus:border-accent/50 focus:bg-surface transition-colors"
          >
            <option value="" className="bg-surface text-textMain">Search across all books</option>
            {books.map((book) => (
              <option key={book.id} value={book.id} className="bg-surface text-textMain">
                {book.title}
              </option>
            ))}
          </select>

          <textarea
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            rows={7}
            placeholder="Example: Which uploaded book feels best for a reader who enjoys introspective literary fiction with a hopeful tone?"
            className="w-full rounded-2xl border border-glassBorder bg-surface/40 px-5 py-4 text-sm text-textMain placeholder-textMuted outline-none focus:border-accent/50 focus:bg-surface transition-colors resize-none"
            required
          />

          <button
            type="submit"
            disabled={loading}
            className="neon-btn w-auto min-w-[200px]"
          >
            {loading ? "Generating answer..." : "Ask the RAG engine"}
          </button>
        </form>

        {error ? <p className="mt-6 text-sm text-red-400">{error}</p> : null}
      </div>

      <div className="glass-panel p-8 relative overflow-hidden">
        <div className="absolute -top-10 -right-10 w-48 h-48 bg-primary/5 rounded-full blur-[60px] pointer-events-none" />
        <div className="flex items-center justify-between relative z-10">
          <div>
            <p className="font-display text-xs uppercase tracking-[0.35em] text-primaryGlow">
              Answer
            </p>
            <h3 className="mt-3 font-display text-2xl font-bold text-textMain">
              Citation-backed response
            </h3>
          </div>
          {result?.retrieved_chunks ? (
            <div className="rounded-full bg-primary/10 border border-primary/20 px-4 py-2 text-xs font-semibold uppercase tracking-[0.2em] text-primaryGlow">
              {result.retrieved_chunks} chunks used
            </div>
          ) : null}
        </div>

        {result ? (
          <div className="mt-8 space-y-6 relative z-10">
            <div className="rounded-3xl border border-glassBorder bg-surface/40 p-6 backdrop-blur-md">
              <div className="font-display text-xs uppercase tracking-[0.25em] text-secondary font-semibold">
                Model answer
              </div>
              <p className="mt-4 whitespace-pre-line text-sm leading-relaxed text-textMain/90">
                {result.answer}
              </p>
            </div>
            <div className="rounded-3xl border border-glassBorder bg-surface/40 p-6 backdrop-blur-md">
              <div className="font-display text-xs uppercase tracking-[0.25em] text-secondary font-semibold">
                Sources
              </div>
              <div className="mt-4 space-y-4">
                {result.sources.map((source) => (
                  <div key={`${source.book_id}-${source.chunk_index}`} className="rounded-2xl border border-glassBorder bg-surface/60 p-5 backdrop-blur">
                    <div className="text-sm font-bold text-textMain">
                      {source.label} {source.title}
                    </div>
                    <div className="mt-1 flex items-center gap-2">
                       <span className="text-xs uppercase tracking-[0.2em] font-semibold text-primaryGlow">Chunk {source.chunk_index}</span>
                       <span className="text-xs text-textMuted">•</span>
                       <span className="text-xs uppercase tracking-[0.2em] font-semibold text-accent">Similarity {source.score}</span>
                    </div>
                    <p className="mt-3 text-sm leading-relaxed text-textMuted/90">{source.excerpt}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        ) : (
          <div className="mt-8 rounded-3xl border border-dashed border-glassBorder bg-surface/20 p-8 text-center text-sm leading-relaxed text-textMuted relative z-10">
            Ask a question to see the generated answer and the chunk citations used to
            ground it.
          </div>
        )}
      </div>
    </section>
  );
}

export default QuestionPage;

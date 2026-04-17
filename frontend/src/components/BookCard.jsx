import { Link } from "react-router-dom";

function BookCard({ book }) {
  return (
    <article className="glass-panel group flex h-full flex-col p-6 hover:-translate-y-2">
      <div className="mb-5 flex items-start justify-between gap-4">
        <div>
          <p className="font-display text-xs uppercase tracking-[0.3em] text-secondary">
            {book.genre || "Unclassified"}
          </p>
          <h2 className="mt-2 font-display text-xl font-bold text-textMain group-hover:text-primaryGlow transition-colors">
            {book.title}
          </h2>
          <p className="mt-1 text-sm font-medium text-textMuted">{book.author || "Unknown Author"}</p>
        </div>
        <div className="flex flex-col items-end whitespace-nowrap rounded-2xl bg-surface/60 border border-glassBorder px-3 py-2 text-right text-xs text-textMuted">
          <div className="font-semibold text-primaryGlow">{book.rating ? `${book.rating.toFixed(1)} / 5` : "No rating"}</div>
          <div className="mt-0.5 opacity-70">{book.review_count ? `${book.review_count} reviews` : "Reviews n/a"}</div>
        </div>
      </div>

      <p className="max-h-24 overflow-hidden text-sm leading-relaxed text-textMuted/90 flex-1 relative">
        {book.summary || book.description || "No description available for this book yet."}
        <span className="absolute bottom-0 left-0 w-full h-8 bg-gradient-to-t from-surfaceHover/60 to-transparent pointer-events-none" />
      </p>

      <div className="mt-6 flex flex-wrap gap-2">
        <span className="rounded-full bg-accent/10 border border-accent/20 px-3 py-1.5 text-xs font-semibold text-accent">
          {book.sentiment || "Awaiting sentiment"}
        </span>
        <span className="rounded-full bg-secondary/10 border border-secondary/20 px-3 py-1.5 text-xs font-semibold text-secondary">
          {book.source_site || "manual"}
        </span>
      </div>

      <div className="mt-6 flex items-center justify-between border-t border-glassBorder pt-5">
        <a
          href={book.book_url}
          target="_blank"
          rel="noreferrer"
          className="text-sm font-medium text-textMuted transition hover:text-white"
        >
          Source Link ↗
        </a>
        <Link
          to={`/books/${book.id}`}
          className="rounded-full bg-white/10 px-5 py-2.5 text-sm font-semibold text-white transition-all hover:bg-primary/20 hover:text-primaryGlow border border-transparent hover:border-primary/30"
        >
          View details
        </Link>
      </div>
    </article>
  );
}

export default BookCard;

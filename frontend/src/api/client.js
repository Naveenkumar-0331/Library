const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/books";

function stripHtml(value) {
  return value
    .replace(/<style[\s\S]*?<\/style>/gi, " ")
    .replace(/<script[\s\S]*?<\/script>/gi, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

async function request(path = "", options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    const contentType = response.headers.get("content-type") || "";

    if (contentType.includes("application/json")) {
      const payload = await response.json();
      const message = payload.detail || payload.raw_error || "Request failed";
      throw new Error(message);
    }

    const message = await response.text();
    const readableMessage = stripHtml(message);
    throw new Error(readableMessage || "Request failed");
  }

  return response.json();
}

export const api = {
  listBooks(query = "") {
    const suffix = query ? `/?q=${encodeURIComponent(query)}` : "/";
    return request(suffix);
  },
  getBook(bookId) {
    return request(`/${bookId}/`);
  },
  getRelatedBooks(bookId) {
    return request(`/${bookId}/related/`);
  },
  uploadBooks(payload) {
    return request("/upload/", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  scrapeBooks(payload) {
    return request("/scrape/", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  askQuestion(payload) {
    return request("/ask/", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
};

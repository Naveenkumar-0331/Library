/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        background: "#030712", // gray-950 base
        surface: "#111827", // gray-900 surface
        surfaceHover: "#1f2937", // gray-800
        primary: "#3b82f6", // blue-500
        primaryGlow: "#60a5fa", // blue-400
        secondary: "#8b5cf6", // violet-500
        accent: "#10b981", // emerald-500
        textMain: "#f9fafb", // gray-50
        textMuted: "#9ca3af", // gray-400
        glass: "rgba(255, 255, 255, 0.03)",
        glassBorder: "rgba(255, 255, 255, 0.08)"
      },
      boxShadow: {
        glow: "0 0 40px -10px rgba(59, 130, 246, 0.5)",
        glowSecondary: "0 0 40px -10px rgba(139, 92, 246, 0.5)",
        glassItem: "0 8px 32px 0 rgba(0, 0, 0, 0.37)"
      },
      fontFamily: {
        display: ["Outfit", "sans-serif"],
        body: ["Inter", "sans-serif"]
      },
      animation: {
        "float": "float 6s ease-in-out infinite",
        "pulse-slow": "pulse 4s cubic-bezier(0.4, 0, 0.6, 1) infinite",
      },
      keyframes: {
        float: {
          "0%, 100%": { transform: "translateY(0)" },
          "50%": { transform: "translateY(-10px)" },
        }
      }
    },
  },
  plugins: [],
};

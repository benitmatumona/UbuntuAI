/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        paper: { DEFAULT: "#f6f3ec", raised: "#fbf9f4" },
        ink: { DEFAULT: "#1c2321", soft: "#5b5a53" },
        line: { DEFAULT: "#e4dfd1", strong: "#d3ccb8" },
        electric: { DEFAULT: "#c4712b", soft: "#f1ddc4" },
        water: { DEFAULT: "#2b6f87", soft: "#d3e6ea" },
        waste: { DEFAULT: "#4b7355", soft: "#dbe5d8" },
        good: "#4b7355",
        warn: "#b8863a",
        alert: "#a1442f",
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "monospace"],
      },
      borderRadius: {
        card: "3px",
      },
    }
  },
  plugins: []
};

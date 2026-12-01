/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        navy: {
          50: "#eef3fb", 100: "#d9e4f5", 200: "#b3c8ea", 300: "#7f9fd0", 400: "#4f77b3",
          500: "#2f5a96", 600: "#1f4274", 700: "#173358", 800: "#0f2543", 900: "#0a1a31", 950: "#06101f",
        },
        teal: {
          50: "#effcfa", 100: "#d3f8f2", 200: "#a8f0e5", 300: "#6fe2d3", 400: "#35cbbb",
          500: "#14b3a4", 600: "#0d9185", 700: "#0f746c", 800: "#115d58", 900: "#124d49",
        },
      },
      fontFamily: { sans: ["Inter", "ui-sans-serif", "system-ui", "Segoe UI", "sans-serif"] },
      boxShadow: { card: "0 1px 2px rgba(10,26,49,.06), 0 4px 16px rgba(10,26,49,.06)" },
    },
  },
  plugins: [],
};

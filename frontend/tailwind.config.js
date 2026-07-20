/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      boxShadow: {
        luxury: '0 1px 3px rgba(0,0,0,0.04)',
      },
    },
  },
  plugins: [],
}

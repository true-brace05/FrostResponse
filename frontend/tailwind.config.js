/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ['System UI', 'Segoe UI', 'Roboto', 'sans-serif'],
        heading: ['System UI', 'Segoe UI', 'Roboto', 'sans-serif'],
        mono: ['ui-monospace', 'Consolas', 'monospace'],
      },
      colors: {
        border: '#e5e4e7',
        input: '#f4f3ec',
        ring: '#aa3bff',
        primary: '#aa3bff',
        secondary: '#c084fc',
        destructive: '#ef4444',
        muted: '#6b6375',
        accent: '#aa3bff',
        'accent-bg': 'rgba(170, 59, 255, 0.1)',
        'accent-border': 'rgba(170, 59, 255, 0.5)',
        'social-bg': 'rgba(244, 243, 236, 0.5)',
      },
    },
  },
  plugins: [],
}
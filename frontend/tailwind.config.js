/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        slate: {
          850: '#172033',
          950: '#0b1120',
        },
        industrial: {
          50: '#f4f6f9',
          100: '#e6ebf2',
          200: '#cbd5e1',
          500: '#2563eb',
          600: '#1d4ed8',
          700: '#1e40af',
          800: '#1e293b',
          900: '#0f172a',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'Segoe UI', 'Roboto', 'sans-serif'],
        mono: ['JetBrains Mono', 'Consolas', 'monospace'],
      },
    },
  },
  plugins: [],
};

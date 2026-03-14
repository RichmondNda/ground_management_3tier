/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: 'class',
  content: [
    './app/**/*.{vue,js,ts}',
    './components/**/*.{vue,js,ts}',
    './layouts/**/*.vue',
    './pages/**/*.vue',
    './plugins/**/*.{js,ts}',
    './nuxt.config.{js,ts}'
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: '#0A06F4',
          50: '#E8E7FE',
          100: '#D1D0FD',
          200: '#A3A1FB',
          300: '#7572F9',
          400: '#4743F7',
          500: '#0A06F4',
          600: '#0805C3',
          700: '#060492',
          800: '#040362',
          900: '#020131'
        }
      }
    }
  },
  plugins: []
}


import type { Config } from 'tailwindcss'

export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: '#3d5a73',
        secondary: '#6c8fa3',
      },
    },
  },
  plugins: [require('@tailwindcss/forms')],
} satisfies Config

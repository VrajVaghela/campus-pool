/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./lib/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        orange: {
          DEFAULT: "#FF5200",
          deep: "#C2410C",
          soft: "#FFF1E8",
        },
        ink: {
          DEFAULT: "#1C1917",
          soft: "#44403C",
        },
        paper: "#FFFFFF",
        mist: "#F6F3EF",
        line: "#E7E0D8",
        veg: "#1F7A4D",
        egg: "#B45309",
        meat: "#9A3412",
      },
      fontFamily: {
        display: ["var(--font-display)", "Palatino", "Georgia", "serif"],
        body: ["var(--font-body)", "Palatino", "Georgia", "serif"],
      },
      boxShadow: {
        card: "0 10px 30px rgba(28, 25, 23, 0.06)",
      },
      borderRadius: {
        card: "20px",
      },
    },
  },
  plugins: [],
};

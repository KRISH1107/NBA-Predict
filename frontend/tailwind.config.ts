import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        surface: "#0b0f17",
        card: "#121826",
        accent: "#ff6a00",
      },
    },
  },
  plugins: [],
};

export default config;

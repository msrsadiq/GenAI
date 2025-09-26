import type { Config } from "tailwindcss";
const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        qubeTeal: { DEFAULT: "#0ea5a4" }
      },
      boxShadow: { card: "0 10px 25px -10px rgba(0,0,0,0.25)" }
    }
  },
  plugins: [],
};
export default config;
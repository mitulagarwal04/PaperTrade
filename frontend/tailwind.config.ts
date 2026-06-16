import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        background: "#0B0D10",
        foreground: "#EDEEF0",
        surface: {
          1: "#13161C",
          2: "#1A1E27",
          3: "#232833",
        },
        primary: {
          DEFAULT: "#EDEEF0",
          foreground: "#0B0D10",
        },
        secondary: {
          DEFAULT: "#A0A5B0",
          foreground: "#0B0D10",
        },
        muted: {
          DEFAULT: "#6B7280",
          foreground: "#9CA3AF",
        },
        accent: {
          DEFAULT: "#2563EB",
          foreground: "#FFFFFF",
        },
        info: {
          DEFAULT: "#2563EB",
          foreground: "#FFFFFF",
        },
        positive: {
          DEFAULT: "#22C55E",
          foreground: "#000000",
          dim: "#166534",
        },
        negative: {
          DEFAULT: "#EF4444",
          foreground: "#FFFFFF",
          dim: "#7F1D1D",
        },
        warning: {
          DEFAULT: "#FBBF24",
          foreground: "#000000",
          dim: "#5B2E0A",
        },
        destructive: {
          DEFAULT: "#DC2626",
          foreground: "#FFFFFF",
        },
        border: {
          DEFAULT: "#2A2F3B",
          subtle: "#1F232E",
        },
        ring: "#2563EB",
        input: "#2A2F3B",
        popover: {
          DEFAULT: "#1A1E27",
          foreground: "#EDEEF0",
        },
        card: {
          DEFAULT: "#13161C",
          foreground: "#EDEEF0",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};

export default config;

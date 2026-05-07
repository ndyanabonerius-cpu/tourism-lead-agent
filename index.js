/**
 * Drop-in embed script.
 *
 * Add to any page:
 *   <script
 *     src="https://your-cdn.com/travel-lead-widget.iife.js"
 *     data-api-key="YOUR_COMPANY_API_KEY"
 *     data-company-name="Sunshine Tours"
 *     data-accent-color="#f97316"
 *     data-greeting="Hi! Where are you dreaming of traveling?"
 *   ></script>
 */
import { createRoot } from "react-dom/client";
import ChatWidget from "./ChatWidget";

function mount() {
  // Find our own script tag to read data-* attributes
  const script =
    document.currentScript ||
    document.querySelector("script[data-api-key]");

  const apiKey      = script?.dataset?.apiKey      || "";
  const companyName = script?.dataset?.companyName || "Travel Assistant";
  const accentColor = script?.dataset?.accentColor || "#2563eb";
  const greeting    = script?.dataset?.greeting    || null;

  const container = document.createElement("div");
  container.id = "tla-widget-root";
  document.body.appendChild(container);

  createRoot(container).render(
    <ChatWidget
      apiKey={apiKey}
      companyName={companyName}
      accentColor={accentColor}
      greeting={greeting}
    />
  );
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", mount);
} else {
  mount();
}

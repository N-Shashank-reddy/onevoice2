// Drives the real UI against the real backend (start it first: `uvicorn app.main:app --port 8000`), with
// VITE_API_BASE=http://localhost:8000. Checks DOM order and behaviour only - jsdom cannot judge pixel layout.
import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import App from "./App.jsx";

const click = (name) => fireEvent.click(screen.getByRole("button", { name }));
const bot = () => document.querySelectorAll(".bubble-bot p.msg").length;

beforeEach(() => { window.scrollTo = vi.fn(); });

async function sendChip(text) {
  const before = bot();
  fireEvent.click(await screen.findByRole("button", { name: text }));
  await waitFor(() => expect(bot()).toBeGreaterThan(before));
}

test("Telugu flow: pay sheet pops up at the top, above the conversation, and scrolls into view", async () => {
  render(<App />);
  await screen.findByText(/DEMO MODE/);
  await sendChip("నాకు సన్ డైరెక్ట్ రీఛార్జ్ చేయాలి");
  await sendChip("డెమో అకౌంట్ వాడండి");
  const plans = await screen.findByLabelText("Available plans");
  expect(within(plans).getAllByRole("button").length).toBe(4);
  expect(plans.textContent).toMatch(/Saves ₹51/);                 // computed saving is on the card
  expect(document.querySelector(".paysheet")).toBeNull();          // nothing pinned yet
  fireEvent.click(within(plans).getByRole("button", { name: /₹250/ }));
  await sendChip("అవును, కొనసాగించండి");
  const sheet = await waitFor(() => { const e = document.querySelector(".paysheet"); expect(e).not.toBeNull(); return e; });
  const app = document.querySelector(".app");
  const kids = [...app.children];
  expect(kids.indexOf(sheet)).toBeLessThan(kids.indexOf(document.querySelector("main")));  // above the chat, not below it
  expect(window.scrollTo).toHaveBeenCalledWith(expect.objectContaining({ top: 0 }));
  fireEvent.click(within(sheet).getByRole("button", { name: /Confirm ₹250/ }));
  await within(sheet).findByRole("button", { name: "Run demo payment" });
  fireEvent.click(within(sheet).getByRole("button", { name: "Run demo payment" }));
  await within(sheet).findByText(/Demo payment successful - no money was transferred/);
  expect(document.querySelector(".bubble-bot p.msg").getAttribute("lang")).toBe("te");   // replies are tagged Telugu
});

test("Kannada can be selected and answers in Kannada script with Kannada plans", async () => {
  render(<App />);
  await screen.findByText(/DEMO MODE/);
  fireEvent.change(screen.getByLabelText("Language"), { target: { value: "kn-en" } });
  await sendChip("ನನಗೆ ಸನ್ ಡೈರೆಕ್ಟ್ ರೀಚಾರ್ಜ್ ಮಾಡಬೇಕು");
  await sendChip("ಡೆಮೊ ಖಾತೆ ಬಳಸಿ");
  const plans = await screen.findByLabelText("Available plans");
  expect(plans.textContent).toMatch(/Kannada pack/);
  expect(plans.textContent).not.toMatch(/Telugu pack/);
  expect([...document.querySelectorAll(".bubble-bot p.msg")].pop().textContent).toMatch(/ಕನ್ನಡ ಪ್ಯಾಕ್/);
});

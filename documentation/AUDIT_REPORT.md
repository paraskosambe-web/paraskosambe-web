# Repository audit report

Scope: the public repositories reachable from your portfolio (paras-kosambe.vercel.app) and the repositories I could clone read-only. GitHub's repository list and API were not reachable from this environment, so **I could not enumerate every repository**; repositories not listed below were not inspected.

## Account facts
- Username: `paraskosambe-web` (GitHub and LinkedIn `paras-kosambe` links verified on your portfolio).
- Profile repository `paraskosambe-web/paraskosambe-web` already existed with an earlier design; this project replaces it.

## Inspected repositories
| Repository | Verdict | Notes |
|---|---|---|
| paras-arts-ai-agent | Featured | Python, FastAPI, OpenRouter (OpenAI-compatible client), MongoDB, React/Vite UI. Tool-based architecture with confirmation for writes. |
| NovaForge---Turning-space-data-into-solutions | Featured | Strong README, tests (Vitest, Playwright), methodology docs, live demo. |
| uptoskills-chatbot-testing | Featured | Complete QA package; numbers in your brief match the README. |
| CodeAlpha-Data-Science-Internship | Featured | Four projects with metrics (93.3% accuracy, R² 0.941, R² 0.979). |
| nexlevr-prompt-engineering-internship | Featured | Beginner, intermediate and advanced tasks. |
| paras-arts-website | Featured | React 19, Vite, TanStack Router, Express, MongoDB, Cloudinary; live site. |
| InsightForge-Data-Workspace | Not featured | No README; pnpm workspace with TypeScript and Python. Add a README before featuring it. |
| Linked from portfolio, not cloned | Listed as links only | Titanic preprocessing and EDA, linear and logistic regression, decision trees, BCG X, British Airways, Tata. |

## Claims that need your confirmation
1. **AI Data Agent capabilities.** The profile now describes CRUD, data cleaning/modification and multi-format data understanding on OpenRouter, as you told me. The latest public commit I can read (`00baf70`, "Improved the ai response") shows OpenRouter, predefined tools, confirmed updates (order status, payment status, featured artwork, service price, FAQ answer) and visualizations, but not create/delete, cleaning or multi-format handling. Push the newest code so the public repository backs the claim, and update that repo's README, which still says Gemini. Email sending is no longer claimed.
2. **UpToSkills RAG development** comes from your brief; it is not visible in any public repository.
3. **Oracle certifications** (OCI 2026 AI Foundations Associate, Agentic AI Foundations Associate) come from your brief. They were not in the first nine entries of your certifications page. Confirm the exact titles.
4. **"25+ certifications"** is your figure; I could count only nine on the visible page.
5. **SAP, Anthropic, OpenAI, Microsoft, EY, Databricks, NASA** are shown only as learning-programme organisations, per your instruction, with no certificate names invented.
6. **Technologies without repository evidence:** Supabase, MySQL and Next.js outside NovaForge are in your brief; I kept them but could not verify them. Cloudinary, MongoDB, Express and Node are verified in the Paras Arts stack.
7. **Elevate Labs** is inferred from the repository name `elevate-labs-task1-...`; your website does not name the company on that card.

## Problems found on your portfolio website (worth fixing)
- Certifications page header says "Placeholder records".
- The "Independent AI & ML Developer" experience card reuses the NEXLEVR Prompt Engineering text.
- The CodeAlpha card contains a stray line of editing text ("bro i want this data in para...").
- The ChatGPT AI QuizOff achievement says "21th among 16000+ students" and also "3000+ student participants", and still has a bracketed `[topics, e.g. ...]` template. The profile quotes only "Rank 21, top 50".
- Several cards' "View Credential" links point to the repository `.git` URL.

## Recommended repository improvements
1. **paras-arts-ai-agent:** `node_modules/` is committed (about 1,200 tracked files). Remove it with `git rm -r --cached agent-ui/node_modules node_modules` (adjust paths) and add it to `.gitignore`. Replace the neon colour scheme in its README with your monochrome style. Add a short "limitations" section and add a repository description.
2. **InsightForge-Data-Workspace:** add a README and description.
3. **paras-arts-website:** add a repository description and homepage link (https://paras-arts.vercel.app/).
4. **All repositories:** set the About description, website and topics (for example `data-science`, `machine-learning`, `nextjs`).
5. **Profile repository:** delete the two screenshots in its root.
6. Pin the six featured repositories on your profile (Profile → Customize your pins).

## Selection rationale
Projects were chosen for technical depth, evidence of real implementation (tests, docs, metrics, live deployments) and relevance to Data Science and AI, not for recency.

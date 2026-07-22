# Portfolio

Projects I've built across automation, web development, parallel computing, and AI — as a Computer Science student working toward a backend / integrations engineering role.

## Projects

### [Rate-Limited CRM Contact Import Pipeline](./n8n-projects/rate-limited-contact-import)
*n8n · HubSpot v3 REST API · JavaScript*

An n8n workflow that bulk-imports contacts into HubSpot while respecting the API's rate limits, using batch processing and timed waits to avoid `429` errors. Includes error handling so a single bad record doesn't halt the batch.

### [Meta Lead-to-CRM Automation with AI Email Response](./zapier-projects/meta-lead-to-crm)
*Zapier · Airtable · Google Gemini · Gmail · Slack*

A multi-step Zap that captures Facebook Lead Ad submissions, stores them in Airtable, sends an AI-generated personalized email reply to the lead, and notifies the team on Slack.

### [Online Book Store](./Online%20Book%20Store)
*Python Flask · SQLite · JavaScript · jQuery · Bootstrap*

A full-stack bookstore with a customer-facing catalogue and an admin management panel. REST API handles auth, book CRUD, image uploads, and cart management. Frontend filters and searches in real time without page reloads.

### [Conway's Game of Life — Parallel MPI Simulation](./Consway%20Game%20of%20Life)
*C · MPI (MPICH) · Linux*

A parallel implementation of Conway's Game of Life using MPI row decomposition and halo exchange, alongside a serial baseline. Includes an automated benchmark script that prints a speedup table and verifies correctness.

### [AI Investment Advisory & Portfolio Optimization System](./Investment%20Advisory%20Portfolio%20System)
*Python · Streamlit · Pandas · Plotly*

A PSX stock advisory system that scores stocks using a six-factor heuristic, processes news articles with propositional logic, and optimizes portfolio weights using hill climbing and simulated annealing. Built as a university AI course project.

## Skills reflected in these projects

- **Automation & Integration:** n8n (self-hosted), Zapier, HubSpot CRM API, REST APIs, Webhooks
- **Web Development:** Python Flask, SQLite, HTML, CSS, JavaScript, jQuery, Bootstrap
- **AI & Algorithms:** Heuristic design, hill climbing, simulated annealing, propositional logic
- **Parallel Computing:** MPI (MPICH), OpenMP
- **Languages:** Python, JavaScript, C/C++
- **Tools:** Git, Docker, Linux

---

*More projects added as I build them.*

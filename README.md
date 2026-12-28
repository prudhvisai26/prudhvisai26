<div align="center">

<img src="./assets/hero.svg" width="100%" alt="Prudhvi Sai Raj Dasari — Software Engineer | Full Stack, Distributed Systems and AI"/>

<br/><br/>

<a href="#about">
  <img src="https://img.shields.io/badge/About-1E293B?style=for-the-badge&labelColor=1E293B" alt="About"/>
</a>
<a href="#experience">
  <img src="https://img.shields.io/badge/Experience-312E81?style=for-the-badge" alt="Experience"/>
</a>
<a href="#projects">
  <img src="https://img.shields.io/badge/Projects-5B21B6?style=for-the-badge" alt="Projects"/>
</a>
<a href="#stack">
  <img src="https://img.shields.io/badge/Tech_Stack-075985?style=for-the-badge" alt="Tech Stack"/>
</a>
<a href="#analytics">
  <img src="https://img.shields.io/badge/Analytics-155E75?style=for-the-badge" alt="Analytics"/>
</a>
<a href="#contact">
  <img src="https://img.shields.io/badge/Contact-115E59?style=for-the-badge" alt="Contact"/>
</a>

</div>

<br/>

<div align="center">

<a href="https://www.linkedin.com/in/prudhvisai26/">
  <img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white" alt="LinkedIn"/>
</a>
&nbsp;
<a href="mailto:prudhvisairaj18@gmail.com">
  <img src="https://img.shields.io/badge/Email-EA4335?style=flat-square&logo=gmail&logoColor=white" alt="Email"/>
</a>
&nbsp;
<a href="https://portfolio-ebon-seven-f17gslia42.vercel.app">
  <img src="https://img.shields.io/badge/Portfolio-7C3AED?style=flat-square&logo=vercel&logoColor=white" alt="Portfolio"/>
</a>
&nbsp;
<a href="https://github.com/prudhvisai26?tab=repositories">
  <img src="https://img.shields.io/badge/Repositories-334155?style=flat-square&logo=github&logoColor=white" alt="Repositories"/>
</a>

</div>

<br/>

<a id="about"></a>

## 01 — About Me

I'm **Prudhvi**, a software engineer based in San Jose, California.

I build full-stack applications, distributed backend services, and developer tools. I'm particularly interested in understanding how systems behave when something changes, a dependency breaks, or a service fails.

<img src="./assets/about.svg" width="100%" alt="Based in San Jose, California. MS Computer Science from San José State University. Currently building CanopySpan Guard."/>

<details>
<summary><strong>More about my engineering interests</strong></summary>

<br/>

- **Distributed Systems** — Consensus, replication, fault tolerance, and database internals.
- **Developer Tools** — Static analysis, API compatibility, and developer productivity.
- **Artificial Intelligence** — AI agents, Model Context Protocol, and explainable machine learning.
- **Problem Solving** — Data structures, algorithms, and system design.

I document my learning through my [DSA repository](https://github.com/prudhvisai26/DSA).

</details>

<br/>

<a id="experience"></a>

## 02 — My Journey

<img src="./assets/experience.svg" width="100%" alt="Sonatus Software Engineer Contract Jun–Dec 2026. MS Computer Science at San José State University May 2026. Accolite Digital Software Engineer Jan 2022–Jun 2024."/>

<details>
<summary><strong>Explore my professional experience</strong></summary>

### Sonatus · Software Engineer (Contract)

`Jun 2026 – Dec 2026` · San Jose, California

- Developed vehicle configuration applications using React, TypeScript, and GraphQL.
- Built real-time diagnostic interfaces using WebSockets and xterm.js.
- Worked on AI-assisted configuration validation using Go and MCP.
- Improved application data loading and cache management with Apollo Client.

### Accolite Digital · Software Engineer

`Jan 2022 – Jun 2024` · Bengaluru, India

- Developed backend services supporting financial transaction processing.
- Implemented reconciliation workflows to identify transaction discrepancies.
- Worked with AWS, Docker, Kubernetes, and Jenkins deployment pipelines.
- Tested API contracts and business logic using JUnit and Mockito.

</details>

<br/>

<a id="projects"></a>

## 03 — Selected Projects

### CanopySpan Guard

<img src="./assets/projects/canopyspan.svg" width="100%" alt="CanopySpan Guard — Cross-repository API change analysis using Go, TypeScript, React, PostgreSQL, and OpenAPI."/>

<details>
<summary><strong>How does CanopySpan Guard work?</strong></summary>

<br/>

When an API producer removes a response field, consumers in other repositories may continue referencing it.

CanopySpan Guard analyzes API changes and identifies the affected consumer code.

```mermaid
flowchart LR
    A["Pull Request"] --> B["OpenAPI Diff"]
    B --> C["Go Analyzer"]
    C --> D["Consumer Analysis"]
    D --> E["PR Findings"]
    D --> F["Dashboard"]

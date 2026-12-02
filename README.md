<p align="center">
  <img src="./assets/hero-banner.svg" width="100%" alt="Íthalo Lima — Software Developer e Computer Science Student" />
</p>

<p align="center">
  <a href="https://github.com/ithlima">
    <img src="./assets/btn-github.svg" alt="GitHub @ithlima" />
  </a>
  <a href="https://www.linkedin.com/in/ithalo-lima-26b3742b2">
    <img src="./assets/btn-linkedin.svg" alt="Perfil no LinkedIn" />
  </a>
</p>

---

## Sobre mim

Sou **Íthalo Lima**, desenvolvedor de software e graduando em **Ciência da Computação** no **IFCE**.

Desenvolvo soluções completas que integram **aplicações web**, **APIs REST**, **modelagem de bancos de dados** e **automação de testes**. Gosto de explorar novas tecnologias, estruturar sistemas com regras de negócio bem definidas e transformar ideias em software funcional, seguro e bem documentado.

<p align="center">
  <img src="./assets/domains-strip.svg" width="100%" alt="Áreas de atuação: Aplicações Web, APIs & Domínio, Bancos de Dados e Qualidade & Entrega" />
</p>

---

## Projetos em destaque

### 01 · Gestão de Finanças Pessoais

<p align="center">
  <a href="https://github.com/ithlima/bd-gestao-financas-pessoais">
    <img src="./assets/project-financas.svg" width="100%" alt="Banner arquitetural do projeto Gestão de Finanças Pessoais" />
  </a>
</p>

Sistema full-stack de controle financeiro pessoal que separa compromissos previstos (**Títulos**) de fatos efetivados (**Movimentações**), apurando dinamicamente a **DRE (Demonstração do Resultado)** e os saldos das contas.

**Principais funcionalidades:**
- DRE dinâmica nos modos **previsto**, **realizado** e **comparativo**, sem tabela redundante.
- Liquidação parcial e total de títulos com **lock pessimista** para integridade concorrente.
- Gestão de contas bancárias, **transferências pareadas**, agendamentos futuros estritos e **estornos atômicos**.
- Autenticação stateless com **JWT**, isolamento multiusuário e recuperação de senha com código de 6 dígitos por e-mail.
- Interface web responsiva (claro/escuro) integrada à API REST documentada com OpenAPI/Swagger.

**Tecnologias:** `TypeScript` · `Next.js 16` · `React 19` · `Tailwind CSS 4` · `shadcn/ui` · `Java 21` · `Spring Boot` · `Spring Security` · `JWT` · `MariaDB` · `OpenAPI` · `JUnit 5`

<p>
  <a href="https://github.com/ithlima/bd-gestao-financas-pessoais">
    <img src="./assets/btn-repo.svg" alt="Ver repositório bd-gestao-financas-pessoais" />
  </a>
  <a href="https://bd-gestao-financas-pessoais.vercel.app">
    <img src="./assets/btn-live-demo.svg" alt="Acessar aplicação online" />
  </a>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/ithlima/bd-gestao-financas-pessoais/main/frontend/public/03-painel.png" width="100%" alt="Painel principal do sistema Gestão de Finanças Pessoais" />
</p>

<details>
<summary>Ver mais capturas da interface (Contas e Resultados DRE)</summary>

<p align="center">
  <img src="https://raw.githubusercontent.com/ithlima/bd-gestao-financas-pessoais/main/frontend/public/04-contas.png" width="49%" alt="Tela de Contas e saldos" />
  <img src="https://raw.githubusercontent.com/ithlima/bd-gestao-financas-pessoais/main/frontend/public/10-resultados.png" width="49%" alt="Tela de Resultados e DRE comparativa" />
</p>

</details>

---

### 02 · EventIF

<p align="center">
  <a href="https://github.com/ithlima/EventIF">
    <img src="./assets/project-eventif.svg" width="100%" alt="Banner arquitetural do projeto EventIF" />
  </a>
</p>

Aplicação web *server-side* para divulgação e gerenciamento de eventos acadêmicos (IFCE), abrangendo inscrições em atividades, controle transacional de vagas, lista de espera automática e emissão de certificados.

**Principais funcionalidades:**
- Ciclo completo de eventos (`Rascunho`, `Publicado`, `Encerrado`) e atividades por categoria.
- Controle transacional de vagas com **lista de espera FIFO** e promoção automática sob lock pessimista.
- Bloqueio automático de **choque de horários** entre atividades inscritas pelo participante.
- Registro de presença e geração dinâmica de certificados imprimíveis e em **PDF (OpenPDF)** apenas para presenças confirmadas.
- Controle de acesso por papéis (`Admin`, `Organizador`, `Participante`) com proteção contra IDOR e suíte de **48 testes JUnit**.

**Tecnologias:** `Java 21` · `Spring Boot 3` · `Spring MVC` · `Thymeleaf` · `Spring Security 6` · `Bootstrap 5` · `MySQL 8.4` · `OpenPDF` · `Docker Compose` · `JUnit 5`

<p>
  <a href="https://github.com/ithlima/EventIF">
    <img src="./assets/btn-repo.svg" alt="Ver repositório EventIF" />
  </a>
</p>

---

### 03 · Biblioteca API

<p align="center">
  <a href="https://github.com/ithlima/biblioteca-api">
    <img src="./assets/project-biblioteca.svg" width="100%" alt="Banner arquitetural do projeto Biblioteca API" />
  </a>
</p>

API REST do sistema de biblioteca online do Movimento Eucarístico Jovem (MEJ), estruturada para gerenciar o acervo bibliográfico, fluxo de empréstimos, penalidades e segurança de acesso.

**Principais funcionalidades:**
- Gestão de catálogo de livros, categorias, controle de exemplares e visibilidade no acervo.
- Ciclo completo de empréstimos (`Solicitado`, `Emprestado`, renovação, `Devolvido`, `Atrasado`, `Cancelado`).
- Aplicação automática de **penalidades** por atraso e bloqueio/desbloqueio administrativo de usuários.
- Autenticação **JWT**, confirmação de cadastro e redefinição de senha com código enviado por e-mail.
- Migrações de banco versionadas com **Flyway**, documentação **Swagger/OpenAPI** e suíte de testes de API com **Robot Framework**.

**Tecnologias:** `Java 21` · `Spring Boot` · `Spring Security` · `JWT` · `MySQL` · `Flyway` · `OpenAPI` · `Robot Framework` · `Docker` · `JUnit 5`

<p>
  <a href="https://github.com/ithlima/biblioteca-api">
    <img src="./assets/btn-repo.svg" alt="Ver repositório biblioteca-api" />
  </a>
</p>

---

## Tecnologias & Ferramentas

<p align="center">
  <img src="./assets/tech-web-api.svg" width="396" alt="Stack de Aplicações Web, Frontend, Backend e APIs" />
  <img src="./assets/tech-data-ops.svg" width="396" alt="Stack de Bancos de Dados, Testes e Infraestrutura" />
</p>

---

## GitHub Analytics

<p align="center">
  <img src="./assets/analytics-activity.svg" width="396" alt="Resumo de atividade e calendário de contribuições no GitHub" />
  <img src="./assets/analytics-languages.svg" width="396" alt="Distribuição de linguagens nos repositórios públicos" />
</p>

---

<p align="center">
  <img src="./assets/footer-banner.svg" width="100%" alt="Íthalo Lima — Software Developer" />
</p>
